"""Execute every generated EP/BVA case (tests/team/api/generated/cases.json) against the running Weblate.

The cases are produced by generate_cases.py from openapi/sqe-units-api.json; nothing is hard-coded here.
For each case: restore the fixture, send the case's request as its actor, then assert
  * the HTTP status, and the error message when the case names one;
  * for accepted writes: the persisted text and state, read back as admin;
  * for refused requests marked 'unchanged': all 5 units identical to before (text, state, count);
  * for list reads: the total count and the number of results on the page.
Set SQE_CASES_FILE to run another generated file (constraint-change demonstration).
"""

import json
import os

import pytest

from conftest import error_detail, short

CASES_FILE = os.environ.get('SQE_CASES_FILE') or os.path.join(os.path.dirname(__file__), 'generated', 'cases.json')
CASES = json.load(open(CASES_FILE, encoding='utf-8'))['cases']


def expand(value):
    if isinstance(value, dict) and '$repeat' in value:
        return value['$repeat'] * value['count']
    if isinstance(value, list):
        return [expand(v) for v in value]
    return value


def resolve(value, fixture):
    if isinstance(value, str) and value.startswith('$unit:'):
        return fixture.ids[value.split(':', 1)[1]]
    return expand(value)


@pytest.mark.parametrize('case', CASES, ids=[c['id'] for c in CASES])
def test_generated_case(case, roles, fixture, observe):
    req = case['request']
    path = case['path']
    for name, value in req.get('path', {}).items():
        path = path.replace('{' + name + '}', str(resolve(value, fixture)))
    body = {k: resolve(v, fixture) for k, v in req['body'].items()} if 'body' in req else None
    exp = case['expect']
    before = fixture.snapshot()
    status, resp = roles[case['actor']].call(case['method'], path, body=body, params=req.get('query') or None)
    after = fixture.snapshot()
    observe({'case': case['id'], 'technique': case['technique'], 'value': case['value'], 'expected': exp.get('status'),
             'status': status, 'error': error_detail(resp) if status >= 400 else None,
             'read_back_welcome': short(after[0]['Welcome'][0]) + [after[0]['Welcome'][1]]})
    assert status == exp['status'], f"{case['id']}: {short(error_detail(resp), 200)}"
    if 'error' in exp:
        assert exp['error'] in error_detail(resp), error_detail(resp)
    if exp.get('unchanged'):
        assert after == before, 'a refused request changes nothing'
    if case['method'] == 'PATCH' and status == 200:
        target, state = fixture.text_state('Welcome')
        assert (target, state) == (expand(exp['target']), exp['state']), 'persisted text and state'
        assert resp['state'] == exp['state'], 'the response reports the stored state'
    if case['method'] == 'GET' and status == 200:
        if 'state' in exp:
            assert (resp['target'], resp['state']) == (exp['target'], exp['state'])
        if 'count' in exp:
            assert resp['count'] == exp['count']
        if 'results' in exp:
            assert len(resp['results']) == exp['results']
        assert after == before, 'a read changes nothing'
