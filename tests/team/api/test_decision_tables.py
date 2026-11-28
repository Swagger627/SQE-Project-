"""Decision tables DT-01 to DT-04 (docs/test-design.md section 1), executed through the API.

Every row asserts the HTTP result and reads the unit back; refused rows assert that nothing changed.
Start states are set as admin; the acting user is the row's role.
"""

import pytest

from conftest import error_detail

APPROVED, TRANSLATED = 30, 20


# ---------------------------------------------------------------- DT-01 approval (BR-02): A = review on, B = review role
@pytest.mark.parametrize('rule, review_on, role, status, message', [
    ('R1', True, 'reviewer', 200, None),
    ('R2', True, 'translator', 400, 'state: You do not have permission to approve translations.'),
    ('R3', False, 'reviewer', 400, 'state: Translation reviews are turned off.'),
    ('R4', False, 'translator', 400, 'state: Translation reviews are turned off.'),
])
def test_api_dt01_approval(roles, fixture, observe, rule, review_on, role, status, message):
    fixture.set_state('Welcome', 'Bienvenido', TRANSLATED)
    fixture.set_review(review_on)
    before = fixture.snapshot()
    got, body = roles[role].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenido'], 'state': APPROVED})
    observe({'rule': rule, 'A_review_on': review_on, 'B_role': role, 'status': got, 'error': error_detail(body) if got >= 400 else None,
             'read_back': fixture.text_state('Welcome')})
    assert got == status, body
    if status == 200:
        assert fixture.text_state('Welcome') == (['Bienvenido'], APPROVED)
    else:
        assert message in error_detail(body) and fixture.snapshot() == before


# ---------------------------------------------------------------- DT-02 approved protection (BR-03): deny if C1 and C2 and not C3
@pytest.mark.parametrize('rule, approved, review_on, role, allowed', [
    ('R1', True, True, 'reviewer', True),
    ('R2', True, True, 'translator', False),
    ('R3', True, False, 'reviewer', True),
    ('R4', True, False, 'translator', True),
    ('R5', False, True, 'reviewer', True),
    ('R6', False, True, 'translator', True),
    ('R7', False, False, 'reviewer', True),
    ('R8', False, False, 'translator', True),
])
def test_api_dt02_edit_approved(roles, fixture, observe, rule, approved, review_on, role, allowed):
    fixture.set_state('Welcome', 'Bienvenido', APPROVED if approved else TRANSLATED)
    fixture.set_review(review_on)
    before = fixture.snapshot()
    got, body = roles[role].patch_unit(fixture.ids['Welcome'], {'target': ['Bienvenidos'], 'state': TRANSLATED})
    observe({'rule': rule, 'C1_approved': approved, 'C2_review_on': review_on, 'C3_role': role, 'status': got,
             'error': error_detail(body) if got >= 400 else None, 'read_back': fixture.text_state('Welcome')})
    if allowed:
        assert got == 200, body
        assert fixture.text_state('Welcome') == (['Bienvenidos'], TRANSLATED)
    else:
        assert got == 403 and 'Only reviewers can change approved strings' in error_detail(body), body
        assert fixture.snapshot() == before


# ---------------------------------------------------------------- DT-03 text and state (BR-04), translator, untranslated unit
MISSING = object()
DT03 = [
    # (cell id, state, target, status, message or stored state)
    ('missing-empty', MISSING, '', 400, 'target.0: This field may not be blank.'),
    ('missing-text', MISSING, 'Hola', 400, 'Please provide both state and target for a partial update'),
    ('0-empty', 0, '', 200, 0),
    ('0-text', 0, 'Hola', 400, 'state: Can not use empty state with non empty target'),
    ('10-empty', 10, '', 400, 'target.0: This field may not be blank.'),
    ('10-text', 10, 'Hola', 200, 10),
    ('11-empty', 11, '', 400, 'target.0: This field may not be blank.'),
    ('11-text', 11, 'Hola', 400, 'state: This state cannot be set manually.'),
    ('12-empty', 12, '', 400, 'target.0: This field may not be blank.'),
    ('12-text', 12, 'Hola', 400, 'state: This state cannot be set manually.'),
    ('20-empty', 20, '', 400, 'target.0: This field may not be blank.'),
    ('20-text', 20, 'Hola', 200, 20),
    ('30-empty', 30, '', 400, 'target.0: This field may not be blank.'),
    ('30-text', 30, 'Hola', 400, 'state: You do not have permission to approve translations.'),
    ('100-empty', 100, '', 400, 'target.0: This field may not be blank.'),
    ('100-text', 100, 'Hola', 400, 'state: Invalid state'),
    ('5-empty', 5, '', 400, 'state: "5" is not a valid choice.'),
    ('5-text', 5, 'Hola', 400, 'state: "5" is not a valid choice.'),
]


@pytest.mark.parametrize('cell, state, target, status, expect', DT03, ids=[c[0] for c in DT03])
def test_api_dt03_text_state(roles, fixture, observe, cell, state, target, status, expect):
    before = fixture.snapshot()
    body = {'target': [target]} if state is MISSING else {'target': [target], 'state': state}
    got, resp = roles['translator'].patch_unit(fixture.ids['Welcome'], body)
    observe({'cell': cell, 'status': got, 'error': error_detail(resp) if got >= 400 else None, 'read_back': fixture.text_state('Welcome')})
    assert got == status, resp
    if status == 200:
        assert fixture.text_state('Welcome') == ([target], expect)
    else:
        assert expect in error_detail(resp) and fixture.snapshot() == before
    if cell == '5-empty':
        assert 'target.0: This field may not be blank.' in error_detail(resp), 'DRF reports every failing field'


# ---------------------------------------------------------------- DT-04 length (BR-01): N = 20, H = 10 * (N + 100) = 1200
@pytest.mark.parametrize('rule, length, enforced, status, stored, failing', [
    ('R1', 20, True, 200, 20, False),
    ('R2', 21, True, 200, 11, True),
    ('R3', 21, False, 200, 20, True),
    ('R4', 1201, True, 400, None, None),
])
def test_api_dt04_length(roles, fixture, observe, rule, length, enforced, status, stored, failing):
    if not enforced:
        fixture.set_enforced([])
    before = fixture.snapshot()
    got, body = roles['translator'].patch_unit(fixture.ids['Save changes'], {'target': ['G' * length], 'state': 20})
    u = fixture.unit('Save changes')
    max_length_failing = fixture.fails_max_length('Save changes')
    observe({'rule': rule, 'length': length, 'enforced': enforced, 'status': got, 'state': u['state'], 'max_length_check_failing': max_length_failing})
    assert got == status, body
    if status == 200:
        assert (u['target'], u['state'], max_length_failing) == (['G' * length], stored, failing)
    else:
        assert 'target: Translation text too long!' in error_detail(body) and fixture.snapshot() == before
