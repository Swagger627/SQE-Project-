"""Scope revalidation: which Weblate functions actually run on the W1/W2 paths (docs/white-box-testing.md section 2).

A profiler hook records every function called from weblate/ during four real operations:
  W1-API  translator PATCH /api/units/{id}/ (state 20)
  W2-API  reviewer PATCH (state 30)
  W1-UI   translator POST of the editor form
  W2-UI   reviewer sends the unit back to Needs editing through the editor form
Each path must reach the inventoried functions expected for it. The full list of called functions with branches
is written to out/whitebox/call_paths.json, so every function that is called but not inventoried can be reviewed
(and is, in the scope table of the white-box document).
"""

import ast
import json
import os
import sys

from django.urls import reverse
from rest_framework.test import APIClient

from weblate.utils.hash import hash_to_checksum
from weblate.utils.state import STATE_APPROVED, STATE_FUZZY, STATE_TRANSLATED

from sqe_base import SQETestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'scripts'))
import weblate  # noqa: E402
from source_inventory import FUNCTIONS, find  # noqa: E402

OUT = os.path.join(os.environ.get('SQE_OUT', 'out/whitebox'), 'call_paths.json')
# the Weblate package actually imported: upstream/weblate/weblate for the pinned release, or the patched copy
# (tests/team/whitebox/run_patched.sh), whose patches keep every line number
WEBLATE = os.path.dirname(os.path.realpath(weblate.__file__))
ROOT = WEBLATE


def inventory_index():
    index = {}
    for fid, path, qual in FUNCTIONS:
        node = find(ast.parse(open(os.path.join(ROOT, path), encoding='utf-8').read()), qual)
        first = min([d.lineno for d in node.decorator_list] + [node.lineno])  # co_firstlineno of decorated functions
        index[(os.path.realpath(os.path.join(ROOT, path)), first)] = fid
    return index


def record(operation):
    calls = set()

    def profiler(frame, event, arg):
        if event == 'call':
            code = frame.f_code
            filename = os.path.realpath(code.co_filename)
            if filename.startswith(WEBLATE) and '/tests/' not in filename and '/migrations/' not in filename:
                calls.add((filename, code.co_firstlineno, code.co_qualname))

    sys.setprofile(profiler)
    try:
        operation()
    finally:
        sys.setprofile(None)
    return calls


class CallPaths(SQETestCase):
    # W1-API does not reach F20: the unit is not approved, so F18's `unit.approved and obj.enable_review ...`
    # short-circuits before reading enable_review (BR-03 C1 false).
    EXPECTED = {
        'W1-API': {'F01', 'F02', 'F03', 'F04', 'F09', 'F10', 'F12', 'F13', 'F14', 'F15', 'F18', 'F19', 'F21', 'F22', 'F23', 'F24', 'F25', 'F26'},
        'W2-API': {'F01', 'F02', 'F09', 'F17', 'F18', 'F19', 'F20', 'F22', 'F25', 'F26'},
        'W1-UI': {'F05', 'F06', 'F07', 'F08', 'F09', 'F10', 'F11', 'F14', 'F15', 'F18', 'F19', 'F22', 'F25', 'F26'},
        'W2-UI': {'F05', 'F06', 'F07', 'F08', 'F09', 'F17', 'F18', 'F19', 'F20', 'F22', 'F26'},
    }

    def api(self, user, state, text='Ahoj\n'):
        client = APIClient()
        client.force_authenticate(user)
        unit = self.unit()
        r = client.patch(reverse('api:unit-detail', kwargs={'pk': unit.pk}), {'target': [text], 'state': state}, format='json')
        assert r.status_code == 200, r.content

    def ui(self, user, text, **extra):
        unit = self.unit()
        self.client.force_login(user)
        data = {'checksum': unit.checksum, 'contentsum': hash_to_checksum(unit.content_hash),
                'translationsum': hash_to_checksum(unit.get_target_hash()), 'initial_state': str(unit.state),
                'target_0': text, **extra}
        r = self.client.post(unit.translation.get_translate_url(), data)
        assert r.status_code == 302, r.status_code

    def test_inventoried_functions_are_on_the_workflow_paths(self):
        self.set_component(check_flags='max-length:20')
        index = inventory_index()
        paths = {
            'W1-API': record(lambda: self.api(self.translator, STATE_TRANSLATED)),
            'W2-API': record(lambda: self.api(self.reviewer, STATE_APPROVED)),
        }
        self.set_unit(self.unit(), '', 0)
        paths['W1-UI'] = record(lambda: self.ui(self.translator, 'Ahoj světe\n'))
        paths['W2-UI'] = record(lambda: self.ui(self.reviewer, 'Ahoj světe\n', review=str(STATE_FUZZY)))
        assert self.unit().state == STATE_FUZZY  # the reviewer really sent it back
        report = {}
        for name, calls in paths.items():
            reached = {index[(f, line)] for f, line, _ in calls if (f, line) in index}
            missing = self.EXPECTED[name] - reached
            assert not missing, (name, sorted(missing))
            report[name] = {'inventoried_reached': sorted(reached),
                            'other_weblate_functions': sorted(f'{os.path.relpath(f, WEBLATE)}:{line} {q}' for f, line, q in calls
                                                              if (f, line) not in index)}
        try:
            with open(OUT, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=1)
        except OSError:
            pass
        assert STATE_TRANSLATED  # imported for the API path
