"""State transitions of one unit (docs/test-design.md section 3), executed through the API.

States: 0 Empty, 10 Needs editing, 11 Needs rewriting, 20 Translated, 30 Approved.
Kinds of rule:
- weblate:  enforced by Weblate for everyone (BR-04);
- role:     allowed or refused depending on the user's team (BR-02, BR-03);
- derived:  the stored state is set by Weblate's enforced quality check (BR-01). The user requested a different
            state, so this is not a transition the user asked for.
States 12 (needs checking) and 100 (read-only) are set only by Weblate itself (source changes, read-only flags)
and are not reachable through W1/W2; they appear only as refused manual targets (D03, D09).
"""

import pytest

from conftest import error_detail

LONG = 'Guardar los cambios ya'   # 22 characters > max-length 20
START = {0: None, 10: ('Bienvenido', 10), 11: (LONG, 20), 20: ('Bienvenido', 20), 30: ('Bienvenido', 30)}

ALLOWED = [
    # id, start, role, target, requested state, stored state, kind
    ('T01', 0, 'translator', 'Bienvenido', 20, 20, 'weblate'),
    ('T02', 0, 'translator', 'Bienvenido', 10, 10, 'weblate'),
    ('T03', 0, 'translator', LONG, 20, 11, 'derived'),
    ('T04', 20, 'reviewer', 'Bienvenido', 30, 30, 'role'),
    ('T05', 20, 'translator', 'Bienvenido', 10, 10, 'weblate'),
    ('T06', 10, 'translator', 'Bienvenido', 20, 20, 'weblate'),
    ('T07', 30, 'reviewer', 'Bienvenido', 10, 10, 'role'),
    ('T08', 30, 'reviewer', 'Bienvenido', 20, 20, 'role'),
    ('T09', 30, 'reviewer', 'Bienvenidos', 30, 30, 'role'),
    ('T10', 11, 'translator', 'Guardar', 20, 20, 'weblate'),
    ('T11', 20, 'translator', '', 0, 0, 'weblate'),
    ('T12', 0, 'reviewer', 'Bienvenido', 30, 30, 'role'),
    ('T13', 20, 'reviewer', LONG, 30, 11, 'derived'),
    ('T14', 30, 'reviewer', '', 0, 0, 'role'),
]

DISALLOWED = [
    # id, start, role, target, requested state, status, message, kind
    ('D01', 0, 'translator', 'Bienvenido', 30, 400, 'You do not have permission to approve translations.', 'role'),
    ('D02', 0, 'translator', 'Bienvenido', 0, 400, 'Can not use empty state with non empty target', 'weblate'),
    ('D03', 10, 'translator', 'Bienvenido', 12, 400, 'This state cannot be set manually.', 'weblate'),
    ('D04', 11, 'translator', LONG, 30, 400, 'You do not have permission to approve translations.', 'role'),
    ('D05', 20, 'translator', 'Bienvenido', 30, 400, 'You do not have permission to approve translations.', 'role'),
    ('D06', 30, 'translator', 'Bienvenida', 20, 403, 'Only reviewers can change approved strings', 'role'),
    ('D07', 30, 'reviewer', 'Bienvenido', 11, 400, 'This state cannot be set manually.', 'weblate'),
    ('D08', 20, 'reviewer', 'Bienvenido', 30, 400, 'Translation reviews are turned off.', 'weblate (configuration)'),
    ('D09', 20, 'translator', 'Bienvenido', 100, 400, 'Invalid state', 'weblate'),
]


def start(fixture, state):
    if START[state]:
        fixture.set_state('Welcome', *START[state])
    assert fixture.text_state('Welcome')[1] == state


@pytest.mark.parametrize('tid, start_state, role, target, requested, stored, kind', ALLOWED, ids=[t[0] for t in ALLOWED])
def test_api_st_allowed(roles, fixture, observe, tid, start_state, role, target, requested, stored, kind):
    start(fixture, start_state)
    status, body = roles[role].patch_unit(fixture.ids['Welcome'], {'target': [target], 'state': requested})
    after = fixture.text_state('Welcome')
    observe({'id': tid, 'kind': kind, 'from': start_state, 'role': role, 'requested': requested, 'status': status,
             'response_state': body.get('state') if isinstance(body, dict) else None, 'read_back': after})
    assert status == 200, body
    assert after == ([target], stored), f'{tid}: expected {start_state} -> {stored}'
    assert body['state'] == stored, 'the response reports the stored state'


@pytest.mark.parametrize('tid, start_state, role, target, requested, status, message, kind', DISALLOWED, ids=[d[0] for d in DISALLOWED])
def test_api_st_disallowed(roles, fixture, observe, tid, start_state, role, target, requested, status, message, kind):
    start(fixture, start_state)
    if tid == 'D08':
        fixture.set_review(False)
    before = fixture.snapshot()
    got, body = roles[role].patch_unit(fixture.ids['Welcome'], {'target': [target], 'state': requested})
    observe({'id': tid, 'kind': kind, 'from': start_state, 'role': role, 'requested': requested, 'status': got, 'error': error_detail(body)})
    assert got == status and message in error_detail(body), body
    assert fixture.snapshot() == before, f'{tid}: refused, so text and state stay {start_state}'
