"""W1 Translate a string: API tests (FR-01 to FR-06). Unit 'Welcome' unless stated; translator unless stated.

API-W1-01 valid translation saved: 0 -> 20, response and read-back agree             FR-01, BR-04
API-W1-02 text over the 20-character check: saved, state 11, failing check            FR-02, BR-01
API-W1-03 text over the hard limit 1200: 400, unit unchanged                          FR-03, BR-01
API-W1-04 text/state mismatch and states that cannot be set manually: 400, unchanged  FR-04, BR-04
API-W1-05 repeated identical save: no change entry, no duplicate unit                 FR-05
API-W1-06 no edit without rights: anonymous 401, outsider 404 (private project)       FR-06
API-W1-07 unit ids: non-existing and non-integer -> 404 for read and write            FR-01 (input validation)
Boundaries and every input partition are covered by the generated cases (test_generated_cases.py).
"""

import pytest

from conftest import error_detail, short

pytestmark = pytest.mark.w1


def test_api_w1_01_valid_translation_saved(roles, fixture, observe):
    assert fixture.text_state('Welcome') == ([''], 0)
    status, body = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 20})
    after = fixture.text_state('Welcome')
    seen_by_translator = roles['translator'].call('GET', f"/api/units/{fixture.ids['Welcome']}/")[1]
    observe({'status': status, 'response_state': body.get('state'), 'read_back': after})
    assert status == 200, body
    assert body['target'] == ['Bienvenido'] and body['state'] == 20, 'response reports the stored values'
    assert after == (['Bienvenido'], 20), 'persisted text and state'
    assert (seen_by_translator['target'], seen_by_translator['state']) == after, 'same view for the acting user'
    assert not fixture.fails_max_length('Welcome'), 'within the 20-character check'


def test_api_w1_02_over_check_limit_saved_as_needs_rewriting(roles, fixture, observe):
    text = 'Guardar los cambios ya'   # 22 characters, flag max-length:20, enforced check max-length
    assert len(text) == 22
    status, body = roles['translator'].patch_unit(fixture.ids['Save changes'], {'target': [text], 'state': 20})
    u = fixture.unit('Save changes')
    observe({'status': status, 'response_state': body.get('state'), 'state': u['state'], 'failing': u['has_failing_check']})
    assert status == 200, body
    assert body['state'] == 11 and u['state'] == 11, 'stored as needs rewriting, although 20 was requested'
    assert u['target'] == [text] and fixture.fails_max_length('Save changes') is True


def test_api_w1_03_over_hard_limit_refused_unchanged(roles, fixture, observe):
    fixture.set_state('Save changes', 'Guardar', 20)
    before = fixture.snapshot()
    status, body = roles['translator'].patch_unit(fixture.ids['Save changes'], {'target': ['G' * 1201], 'state': 20})
    observe({'status': status, 'error': error_detail(body)})
    assert status == 400 and 'target: Translation text too long!' in error_detail(body), body
    assert fixture.snapshot() == before, 'refused request changes nothing'


@pytest.mark.parametrize('target, state, message', [
    ('Bienvenido', 0, 'state: Can not use empty state with non empty target'),
    ('', 20, 'target.0: This field may not be blank.'),
    ('Bienvenido', 11, 'state: This state cannot be set manually.'),
    ('Bienvenido', 12, 'state: This state cannot be set manually.'),
    ('Bienvenido', 100, 'state: Invalid state'),
], ids=['text-with-state-0', 'empty-with-state-20', 'state-11', 'state-12', 'state-100'])
def test_api_w1_04_text_state_mismatch_refused(roles, fixture, observe, target, state, message):
    before = fixture.snapshot()
    status, body = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': [target], 'state': state})
    observe({'target': target, 'state': state, 'status': status, 'error': error_detail(body)})
    assert status == 400 and message in error_detail(body), body
    assert fixture.snapshot() == before


def test_api_w1_05_repeated_identical_save_is_idempotent(roles, fixture, observe):
    body = {'target': ['Bienvenido'], 'state': 20}
    s1, _ = roles['translator'].patch_unit(fixture.ids['Welcome'], body)
    changes_after_first = fixture.change_count()
    s2, r2 = roles['translator'].patch_unit(fixture.ids['Welcome'], body)
    observe({'first': s1, 'second': s2, 'changes_after_first': changes_after_first, 'changes_after_second': fixture.change_count()})
    assert (s1, s2) == (200, 200)
    assert fixture.text_state('Welcome') == (['Bienvenido'], 20) and r2['state'] == 20
    assert fixture.change_count() == changes_after_first, 'no new change entry for an unchanged save'
    assert len(fixture.ids) == 5 and fixture.snapshot()[1] == 5, 'no duplicate unit'


@pytest.mark.parametrize('role, method, expected', [
    ('anonymous', 'PATCH', 401),
    ('anonymous', 'GET', 404),
    ('outsider', 'PATCH', 404),
    ('outsider', 'GET', 404),
], ids=['anonymous-write', 'anonymous-read', 'outsider-write', 'outsider-read'])
def test_api_w1_06_no_access_without_rights(roles, fixture, observe, role, method, expected):
    before = fixture.snapshot()
    body = {'target': ['Bienvenido'], 'state': 20} if method == 'PATCH' else None
    status, resp = roles[role].call(method, f"/api/units/{fixture.ids['Welcome']}/", body)
    list_status = roles[role].call('GET', f'/api/translations/sqe-translation-test/sqe-interface-strings/es/')[0]
    observe({'role': role, 'method': method, 'status': status, 'translation_read': list_status, 'error': error_detail(resp)})
    assert status == expected, resp
    assert list_status == 404, 'the private project is not visible'
    assert fixture.snapshot() == before


@pytest.mark.parametrize('unit_ref', ['999999999', 'abc', '0'])
@pytest.mark.parametrize('method', ['GET', 'PATCH'])
def test_api_w1_07_invalid_unit_id_not_found(roles, fixture, observe, unit_ref, method):
    before = fixture.snapshot()
    body = {'target': ['Bienvenido'], 'state': 20} if method == 'PATCH' else None
    status, resp = roles['translator'].call(method, f'/api/units/{unit_ref}/', body)
    observe({'id': unit_ref, 'method': method, 'status': status, 'error': short(error_detail(resp), 80)})
    assert status == 404, resp
    assert fixture.snapshot() == before
