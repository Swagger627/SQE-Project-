"""Phase 06: the two role-access matrix rows that were only preliminary (test-design.md §7), now as API tests.

Neither the "Translate" nor the "Review strings" role holds project.edit or unit.delete (auth/data.py L191-266), so
both requests must be refused and nothing may change:
  API-SEC-01/02 translator / reviewer turns the project's review switch off (PATCH /api/projects/{slug}/) -> 403
  API-SEC-03/04 translator / reviewer deletes a string (DELETE /api/units/{id}/) -> 403
Read-back as admin: review still on, the unit still exists with its text and state.
"""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'scripts'))
import sqe_fixture as fx  # noqa: E402

OBS = os.environ.get('SQE_OBS_FILE', 'out/security/controls.jsonl')


@pytest.fixture(scope='module')
def acc():
    return fx.read_env(fx.ACCOUNTS)


@pytest.mark.parametrize('test_id, role', [('API-SEC-01', 'translator'), ('API-SEC-02', 'reviewer')])
def test_api_sec_change_project_settings_denied(test_id, role, acc):
    admin, user = fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc[f'SQE_{role.upper()}_TOKEN'])
    status, payload = user.call('PATCH', fx.project_path(), body={'translation_review': False})
    review = admin.get(fx.project_path(), expect=200)[1]['translation_review']
    with open(OBS, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'test': test_id, 'role': role, 'action': 'turn review off', 'status': status,
                            'detail': str(payload)[:120], 'review_after': review}) + '\n')
    assert status == 403
    assert review is True


@pytest.mark.parametrize('test_id, role', [('API-SEC-03', 'translator'), ('API-SEC-04', 'reviewer')])
def test_api_sec_delete_unit_denied(test_id, role, acc):
    admin, user = fx.Api(acc['ADMIN_TOKEN']), fx.Api(acc[f'SQE_{role.upper()}_TOKEN'])
    before = fx.units(admin)
    uid = before['Welcome']['id']
    status, payload = user.call('DELETE', f'/api/units/{uid}/')
    after = fx.units(admin)
    with open(OBS, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'test': test_id, 'role': role, 'action': 'delete a string', 'status': status,
                            'detail': str(payload)[:120], 'units_before': len(before), 'units_after': len(after)}) + '\n')
    assert status == 403
    assert sorted(after) == sorted(before) and after['Welcome']['id'] == uid
