"""Basis paths of the F15 control-flow graph (docs/white-box-testing.md section 3), executed on the real function.

F15 validate_translation_text_change, weblate/trans/validators.py L98-125. V(G) = 6, so 6 independent paths.
Each test traces the lines that ran inside F15 (sys.settrace, limited to validators.py L109-125) and checks the
path's markers: which blocks executed and whether the second operand of `added or sum(...) > sum(...)` (D3b,
the sum generator expressions on L119-121) was evaluated.

    B1 L109 D1 new == old?          B2 L110 return
    B3 L111-113 D2 more items?      B4 L114 validate_multivalue_size
    B5 L115-119 D3a added?          B6 L119-121 D3b total grows?
    B7 L122 validate_multivalue_size
    B8 L123-124 D4 any added text longer than H?     B9 L125 raise
"""

import sys

from weblate.trans import validators
from weblate.trans.validators import TranslationTextTooLongError, validate_translation_text_change

from sqe_base import SQETestCase


def trace_f15(call):
    seen = set()
    filename = validators.__file__

    def local(frame, event, arg):
        if event == 'line':
            seen.add((frame.f_code.co_name, frame.f_lineno))
        return local

    def global_trace(frame, event, arg):
        if frame.f_code.co_filename == filename and 109 <= frame.f_lineno <= 125 or \
                frame.f_code is validate_translation_text_change.__code__:
            return local
        return None

    sys.settrace(global_trace)
    error = None
    try:
        call()
    except TranslationTextTooLongError as exc:
        error = exc
    finally:
        sys.settrace(None)
    lines = {line for name, line in seen if name == 'validate_translation_text_change'}
    markers = {
        'B2 return identical': 110 in lines,
        'B4 count check': 114 in lines,
        'D3b total evaluated': any(name == '<genexpr>' and 119 <= line <= 121 for name, line in seen),
        'B7 size check': 122 in lines,
        'B9 raise': 125 in lines,
    }
    return markers, error


class F15BasisPaths(SQETestCase):
    def setUp(self):
        super().setUp()
        self.set_component(check_flags='max-length:20')  # H = 1200
        self.u = self.unit()

    def check(self, call, **expected):
        markers, error = trace_f15(call)
        want = {'B2 return identical': False, 'B4 count check': False, 'D3b total evaluated': False,
                'B7 size check': False, 'B9 raise': False}
        want.update({k.replace('_', ' '): v for k, v in expected.items()})
        assert markers == want, markers
        assert (error is not None) == want['B9 raise']

    def test_P1_identical_text(self):
        """B1(T) -> B2 -> exit"""
        self.check(lambda: validate_translation_text_change(self.u, ['Ahoj'], ['Ahoj']), B2_return_identical=True)

    def test_P2_reordered_nothing_added_no_growth(self):
        """B1(F) -> B3(F) -> B5(F) -> B6(F) -> B8(F) -> exit"""
        self.check(lambda: validate_translation_text_change(self.u, ['b', 'a'], ['a', 'b']), D3b_total_evaluated=True)

    def test_P3_more_items_with_new_text(self):
        """B1(F) -> B3(T) -> B4 -> B5(T) -> B7 -> B8(F) -> exit"""
        self.check(lambda: validate_translation_text_change(self.u, ['a', 'b'], ['a']), B4_count_check=True, B7_size_check=True)

    def test_P4_new_text_within_hard_limit(self):
        """B1(F) -> B3(F) -> B5(T) -> B7 -> B8(F) -> exit"""
        self.check(lambda: validate_translation_text_change(self.u, ['x' * 1200], ['old']), B7_size_check=True)

    def test_P5_total_grows_without_new_text(self):
        """B1(F) -> B3(F) -> B5(F) -> B6(T) -> B7 -> B8(F) -> exit"""
        self.check(lambda: validate_translation_text_change(self.u, ['bb', 'bb'], ['a', 'bb']), D3b_total_evaluated=True, B7_size_check=True)

    def test_P6_new_text_above_hard_limit(self):
        """B1(F) -> B3(F) -> B5(T) -> B7 -> B8(T) -> B9 raise"""
        self.check(lambda: validate_translation_text_change(self.u, ['x' * 1201], ['old']), B7_size_check=True, B9_raise=True)
