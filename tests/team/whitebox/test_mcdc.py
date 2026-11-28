"""MCC and MC/DC on the critical module weblate/auth/permissions.py, executed against the real source.

BR-03, F18 check_edit_approved, L845-849 (decision D = deny the edit):

    if (unit.approved                                                            # C1
        and obj.enable_review                                                    # C2
        and not check_unit_review(user, "unit.review", obj, skip_enabled=True)): # C3 = the user may review
        return Denied("Only reviewers can change approved strings. ...")

    D = C1 and C2 and not C3. Inputs: C1 via the unit state (30 approved / 20 translated), C2 via the project's
    translation_review, C3 via the acting user (reviewer / translator). Both users may edit, so when D is false the
    function continues to check_can_edit and returns Allowed.

BR-02, F17 check_unit_review for a Translation (decision = approval allowed):

    if not obj.enable_review: return Denied("Translation reviews are turned off.")   # A
    return check_can_edit(user, "unit.review", obj)                                   # B = review role

    Allowed = A and B. Inputs: A via translation_review, B via reviewer / translator.

Short circuit: Python stops at the first false operand. Each test records which conditions were actually
evaluated: C2 through Translation.enable_review's cached_property (present in the instance __dict__ after it is
read), C3 and B through a call-recording wrapper around the real check_unit_review / check_can_edit (wraps=, so the
real function still runs and decides). Every executed row is appended to out/whitebox/mcdc_rows.jsonl.
"""

import json
import os
from itertools import product
from unittest import mock

from weblate.auth import permissions
from weblate.auth.models import User
from weblate.auth.permissions import check_edit_approved, check_unit_review

from sqe_base import SQETestCase

ROWS = os.path.join(os.environ.get('SQE_OUT', 'out/whitebox'), 'mcdc_rows.jsonl')
DENY_APPROVED = 'Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed.'


def record(row):
    try:
        with open(ROWS, 'a', encoding='utf-8') as f:
            f.write(json.dumps(row) + '\n')
    except OSError:
        pass  # read-only output (for example during mutation runs): the assertions are what matters


class BR03Base(SQETestCase):
    def run_br03(self, c1, c2, c3):
        self.set_project(translation_review=c2)
        unit = self.set_unit(self.unit(), 'Ahoj světe!\n', 30 if c1 else 20)
        user = User.objects.get(pk=(self.reviewer if c3 else self.translator).pk)
        with mock.patch.object(permissions, 'check_unit_review', wraps=permissions.check_unit_review) as c3_spy:
            result = check_edit_approved(user, 'unit.edit', unit)
        evaluated = {'C1': True, 'C2': 'enable_review' in unit.translation.__dict__, 'C3': c3_spy.called}
        # the arranged inputs really give the intended condition values (checked after the decision was recorded)
        actual = (unit.approved, unit.translation.enable_review,
                  bool(check_unit_review(user, 'unit.review', unit.translation, skip_enabled=True)))
        assert actual == (c1, c2, c3), actual
        return result, evaluated


# DT-02 row numbering (test-design.md section 1): R1 = TTT ... R8 = FFF
BR03_ROWS = {f'R{i + 1}': combo for i, combo in enumerate(product((True, False), repeat=3))}


def make_br03_test(row, c1, c2, c3):
    def test(self):
        deny_expected = c1 and c2 and not c3
        result, evaluated = self.run_br03(c1, c2, c3)
        # short-circuit rule: C2 is read only when C1 is true; C3 only when C1 and C2 are true
        assert evaluated == {'C1': True, 'C2': c1, 'C3': c1 and c2}
        if deny_expected:
            assert not result and result.reason == DENY_APPROVED
        else:
            assert result, getattr(result, 'reason', result)
        record({'rule': 'BR-03', 'function': 'F18 check_edit_approved L845-849', 'row': row,
                'C1_approved': c1, 'C2_enable_review': c2, 'C3_can_review': c3, 'evaluated': evaluated,
                'decision_deny': deny_expected, 'outcome': 'Denied' if not result else 'Allowed',
                'test': f'test_mcdc.py::BR03MCC::test_mcc_{row}'})
    test.__name__ = f'test_mcc_{row}'
    test.__doc__ = f'BR-03 MCC {row}: C1={c1} C2={c2} C3={c3} -> deny={c1 and c2 and not c3}'
    return test


class BR03MCC(BR03Base):
    """All 8 combinations of C1, C2, C3 (complete MCC)."""


for _row, (_c1, _c2, _c3) in BR03_ROWS.items():
    setattr(BR03MCC, f'test_mcc_{_row}', make_br03_test(_row, _c1, _c2, _c3))


class BR03MCDC(BR03Base):
    """MC/DC independence pairs: in each pair only one condition changes and the decision flips."""

    PAIRS = {'C1': ('R2', 'R6'), 'C2': ('R2', 'R4'), 'C3': ('R2', 'R1')}

    def check_pair(self, condition):
        a, b = self.PAIRS[condition]
        (ra, _), (rb, _) = self.run_br03(*BR03_ROWS[a]), self.run_br03(*BR03_ROWS[b])
        changed = [name for name, x, y in zip(('C1', 'C2', 'C3'), BR03_ROWS[a], BR03_ROWS[b]) if x != y]
        assert changed == [condition]
        assert bool(ra) != bool(rb)  # the decision flips
        record({'rule': 'BR-03', 'mcdc_condition': condition, 'pair': [a, b], 'outcomes': [bool(ra), bool(rb)],
                'test': f'test_mcdc.py::BR03MCDC::test_pair_{condition}'})

    def test_pair_C1(self):
        self.check_pair('C1')

    def test_pair_C2(self):
        self.check_pair('C2')

    def test_pair_C3(self):
        self.check_pair('C3')


class BR02MCCAndMCDC(SQETestCase):
    """BR-02 approval eligibility: A = enable_review, B = review role. All 4 combinations, then the MC/DC pairs."""

    def run_br02(self, a, b):
        self.set_project(translation_review=a)
        translation = self.tr()
        user = User.objects.get(pk=(self.reviewer if b else self.translator).pk)
        with mock.patch.object(permissions, 'check_can_edit', wraps=permissions.check_can_edit) as b_spy:
            result = check_unit_review(user, 'unit.review', translation)
        return result, {'A': True, 'B': b_spy.called}

    def test_mcc_all_combinations(self):
        expected_reason = {(True, False): 'You do not have permission to approve translations.',
                           (False, True): 'Translation reviews are turned off.',
                           (False, False): 'Translation reviews are turned off.'}
        for a, b in product((True, False), repeat=2):
            with self.subTest(A=a, B=b):
                result, evaluated = self.run_br02(a, b)
                assert evaluated == {'A': True, 'B': a}  # B is not evaluated when A is false
                if a and b:
                    assert result
                else:
                    assert not result and result.reason == expected_reason[(a, b)]
                record({'rule': 'BR-02', 'function': 'F17 check_unit_review L795-802, L815', 'A_enable_review': a,
                        'B_review_role': b, 'evaluated': evaluated, 'outcome': 'Allowed' if result else 'Denied',
                        'test': 'test_mcdc.py::BR02MCCAndMCDC::test_mcc_all_combinations'})

    def test_mcdc_pairs(self):
        tt, _ = self.run_br02(True, True)
        ft, _ = self.run_br02(False, True)
        tf, _ = self.run_br02(True, False)
        assert bool(tt) and not ft  # A: (T,T) <-> (F,T)
        assert bool(tt) and not tf  # B: (T,T) <-> (T,F)
        record({'rule': 'BR-02', 'mcdc': {'A': ['TT', 'FT'], 'B': ['TT', 'TF']}, 'test': 'test_mcdc.py::BR02MCCAndMCDC::test_mcdc_pairs'})


class F20EnableReviewMCC(SQETestCase):
    """F20: enable_review = project_review and (workflow is None or workflow.translation_review); 2 x 3 combinations."""

    def test_combinations(self):
        for project_review, workflow in product((True, False), (None, True, False)):
            with self.subTest(project_review=project_review, workflow=workflow):
                self.set_project(translation_review=project_review)
                from weblate.trans.models.workflow import WorkflowSetting
                WorkflowSetting.objects.filter(project=self.project).delete()
                if workflow is not None:
                    self.workflow(translation_review=workflow)
                expected = project_review and (workflow is None or workflow)
                assert self.tr().enable_review is expected
