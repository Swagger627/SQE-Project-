"""W2 Review a translation: API tests (FR-07 to FR-11). Each test first runs W1 on the SAME unit ('Welcome')
as the translator, then reviews it.

API-W2-01 reviewer reads the unit written by W1 (unit and list endpoints)              FR-07
API-W2-02 reviewer approves: 20 -> 30                                                  FR-08, BR-02
API-W2-03 translator's approval refused (400), unchanged                               FR-09, BR-02
API-W2-04 approval with review turned off refused (400), unchanged                     FR-09, BR-02
API-W2-05 send back for editing (30 -> 10), then the translator corrects it (10 -> 20)  FR-10
API-W2-06 translator cannot change an approved unit (text or state): 403, unchanged    FR-11, BR-03
API-W2-07 reviewer may edit an approved unit and keep or change its state             FR-11, BR-03
API-W2-08 repeated approval: 200, still 30, no new change entry                        FR-05, FR-08
The full decision tables are in test_decision_tables.py; FR-12 (stale editor) in test_fr12_stale_editor.py.
"""

import pytest

from conftest import TRANSLATION, error_detail

pytestmark = pytest.mark.w2


def w1(roles, fixture, text='Bienvenido'):
    status, _ = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': [text], 'state': 20})
    assert status == 200 and fixture.text_state('Welcome') == ([text], 20)


def test_api_w2_01_reviewer_reads_w1_unit(roles, fixture, observe):
    w1(roles, fixture)
    status, u = roles['reviewer'].call('GET', f"/api/units/{fixture.ids['Welcome']}/")
    ls, page = roles['reviewer'].call('GET', f'{TRANSLATION}units/', params={'q': 'state:translated'})
    observe({'status': status, 'target': u.get('target'), 'state': u.get('state'), 'list_status': ls, 'listed': [x['source'] for x in page.get('results', [])]})
    assert status == 200 and (u['target'], u['state']) == (['Bienvenido'], 20)
    assert ls == 200 and [x['id'] for x in page['results']] == [fixture.ids['Welcome']], 'listed as waiting for review'


def test_api_w2_02_reviewer_approves(roles, fixture, observe):
    w1(roles, fixture)
    status, body = roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    observe({'status': status, 'response_state': body.get('state'), 'read_back': fixture.text_state('Welcome')})
    assert status == 200 and body['state'] == 30
    assert fixture.text_state('Welcome') == (['Bienvenido'], 30)
    assert fixture.unit('Welcome')['approved'] is True


def test_api_w2_03_translator_approval_refused(roles, fixture, observe):
    w1(roles, fixture)
    before = fixture.snapshot()
    status, body = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    observe({'status': status, 'error': error_detail(body)})
    assert status == 400 and 'state: You do not have permission to approve translations.' in error_detail(body)
    assert fixture.snapshot() == before


def test_api_w2_04_approval_with_review_off_refused(roles, fixture, observe):
    w1(roles, fixture)
    fixture.set_review(False)
    before = fixture.snapshot()
    status, body = roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    observe({'status': status, 'error': error_detail(body)})
    assert status == 400 and 'state: Translation reviews are turned off.' in error_detail(body)
    assert fixture.snapshot() == before


def test_api_w2_05_send_back_then_correct(roles, fixture, observe):
    w1(roles, fixture)
    s1, _ = roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    s2, _ = roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 10})
    after_send_back = fixture.text_state('Welcome')
    s3, _ = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': ['Te damos'], 'state': 20})
    observe({'approve': s1, 'send_back': s2, 'after_send_back': after_send_back, 'fix': s3, 'final': fixture.text_state('Welcome')})
    assert (s1, s2, s3) == (200, 200, 200)
    assert after_send_back == (['Bienvenido'], 10)
    assert fixture.text_state('Welcome') == (['Te damos'], 20)


@pytest.mark.parametrize('target, state', [('Bienvenida', 30), ('Bienvenida', 20), ('Bienvenido', 20), ('Bienvenido', 10), ('', 0)],
                         ids=['new-text-keep-approved', 'new-text-unapprove', 'state-only-20', 'state-only-10', 'clear'])
def test_api_w2_06_translator_cannot_change_approved(roles, fixture, observe, target, state):
    w1(roles, fixture)
    roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    before = fixture.snapshot()
    status, body = roles['translator'].patch_unit(fixture.ids['Welcome'], {'target': [target], 'state': state})
    observe({'target': target, 'state': state, 'status': status, 'error': error_detail(body)})
    # The edit permission (F02 L4896-4898, BR-03) is checked before the approval permission (L4900-4903), so every
    # change by a translator to an approved unit is refused with 403, including a request for state 30.
    assert status == 403 and 'Only reviewers can change approved strings' in error_detail(body), body
    assert fixture.snapshot() == before and fixture.text_state('Welcome') == (['Bienvenido'], 30)


@pytest.mark.parametrize('target, state, stored', [('Bienvenidos', 30, 30), ('Bienvenido', 20, 20), ('Bienvenido', 10, 10), ('', 0, 0)],
                         ids=['edit-keep-approved', 'unapprove', 'send-back', 'clear'])
def test_api_w2_07_reviewer_may_change_approved(roles, fixture, observe, target, state, stored):
    w1(roles, fixture)
    roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': 30})
    status, body = roles['reviewer'].patch_unit(fixture.ids['Welcome'], {'target': [target], 'state': state})
    observe({'target': target, 'state': state, 'status': status, 'read_back': fixture.text_state('Welcome')})
    assert status == 200, body
    assert fixture.text_state('Welcome') == ([target], stored)


def test_api_w2_08_repeated_approval_is_idempotent(roles, fixture, observe):
    w1(roles, fixture)
    body = {'target': ['Bienvenido'], 'state': 30}
    s1, _ = roles['reviewer'].patch_unit(fixture.ids['Welcome'], body)
    count = fixture.change_count()
    s2, _ = roles['reviewer'].patch_unit(fixture.ids['Welcome'], body)
    observe({'first': s1, 'second': s2, 'changes': [count, fixture.change_count()]})
    assert (s1, s2) == (200, 200) and fixture.text_state('Welcome') == (['Bienvenido'], 30)
    assert fixture.change_count() == count
