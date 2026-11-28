"""BR-01 length rules, white-box (F12-F16, F21, F03, F04).

N = the max-length check limit (flag), H = the hard limit 10 * (N + 100). With the flag max-length:20, N = 20 and
H = 1200, as in the SQE application fixture. Boundaries are tested at 3 points (below, at, above).
"""

from unittest import mock

from django.test import override_settings
from rest_framework.exceptions import ValidationError as DRFValidationError

from weblate.api.serializers import UnitWriteSerializer
from weblate.checks.chars import MaxLengthCheck
from weblate.trans.models import Unit
from weblate.trans.validators import (
    DEFAULT_TRANSLATION_MAX_LENGTH,
    MAX_TRANSLATION_ALTERNATIVES,
    MAX_TRANSLATION_TOTAL_LENGTH,
    TranslationTextTooLongError,
    get_translation_text_max_length,
    validate_multivalue_size,
    validate_translation_text_change,
    validate_translation_text_length,
)

from sqe_base import SQETestCase


class F12GetMaxLength(SQETestCase):
    def test_unsaved_unit_uses_fallback(self):
        assert Unit(translation=self.tr()).get_max_length() == 10000

    def test_flag_defines_n(self):
        self.set_component(check_flags='max-length:20')
        assert self.unit().get_max_length() == 20

    def test_source_unit_is_not_limited(self):
        assert self.unit(language='en').get_max_length() == 10000

    def test_source_unit_with_intermediate_file_is_limited_by_source_length(self):
        self.set_component(intermediate='po/intermediate.po')
        assert self.unit(language='en').get_max_length() == len(self.HELLO) * 10  # 140

    def test_translation_limited_by_source_length(self):
        assert self.unit().get_max_length() == max(100, len(self.HELLO) * 10)
        long_source = 'Try Weblate at <https://demo.weblate.org/>!\n'
        assert self.unit(long_source).get_max_length() == len(long_source) * 10

    @override_settings(LIMIT_TRANSLATION_LENGTH_BY_SOURCE_LENGTH=False)
    def test_setting_off_uses_fallback(self):
        assert self.unit().get_max_length() == 10000


class F13HardLimit(SQETestCase):
    def test_h_follows_n(self):
        self.set_component(check_flags='max-length:20')
        assert get_translation_text_max_length(self.unit()) == 1200

    def test_value_error_uses_default(self):
        # get_max_length raises ValueError only for an unparsable flag value, which flag validation prevents
        # from being stored; the defensive branch is exercised by making the real call raise.
        with mock.patch.object(Unit, 'get_max_length', side_effect=ValueError):
            assert get_translation_text_max_length(self.unit()) == 10 * (DEFAULT_TRANSLATION_MAX_LENGTH + 100)


class F14ValidateLength(SQETestCase):
    def setUp(self):
        super().setUp()
        self.set_component(check_flags='max-length:20')
        self.u = self.unit()

    def test_bva_hard_limit(self):
        for length, ok in ((1199, True), (1200, True), (1201, False)):
            with self.subTest(length=length):
                if ok:
                    validate_translation_text_length(self.u, ['x' * length])
                else:
                    with self.assertRaises(TranslationTextTooLongError) as err:
                        validate_translation_text_length(self.u, ['x' * length])
                    assert err.exception.messages == ['Translation text too long!']

    def test_add_alternative_appends_empty_text(self):
        validate_translation_text_length(self.u, ['ok'], add_alternative=True)
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_length(self.u, ['x' * 1201], add_alternative=True)

    def test_allow_stored_delegates_to_change_validation(self):
        stored = self.set_unit(self.u, 'y' * 1500, 20)  # stored text above H (e.g. from the repository)
        validate_translation_text_length(stored, ['y' * 1500], allow_stored=True)  # unchanged: accepted
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_length(stored, ['z' * 1201], allow_stored=True)


class F15ValidateChange(SQETestCase):
    def setUp(self):
        super().setUp()
        self.set_component(check_flags='max-length:20')
        self.u = self.unit()

    def test_identical_text_is_not_validated(self):
        validate_translation_text_change(self.u, ['x' * 5000], ['x' * 5000])

    def test_new_text_bva(self):
        for length, ok in ((1199, True), (1200, True), (1201, False)):
            with self.subTest(length=length):
                call = lambda: validate_translation_text_change(self.u, ['x' * length], ['old'])
                if ok:
                    call()
                else:
                    self.assertRaises(TranslationTextTooLongError, call)

    def test_reused_stored_text_is_accepted_even_above_h(self):
        validate_translation_text_change(self.u, ['b', 'a' * 2000], ['a' * 2000, 'b'])  # reordered, nothing added

    def test_stored_crlf_text_counts_as_stored(self):
        validate_translation_text_change(self.u, ['a' * 1500 + '\n'], ['a' * 1500 + '\r\n'])

    def test_growth_without_new_text_checks_multivalue_size(self):
        self.set_component(file_format='tbx')  # a multivalue format (has_multiple_strings)
        u = self.unit()
        big = 'x' * 99_999
        old = [big, 'a', 'b']  # 100,001 characters stored (more than the aggregate maximum, e.g. from the file)
        # reordering: same count, nothing added, no growth -> the aggregate size is not re-validated
        validate_translation_text_change(u, ['b', big, 'a'], old)
        # same count, nothing added, but a stored text is repeated so the total grows -> validated and refused
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_change(u, [big, big, 'a'], old)

    def test_more_alternatives_checked_first(self):
        self.set_component(file_format='tbx')
        u = self.unit()
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_change(u, ['a'] * (MAX_TRANSLATION_ALTERNATIVES + 1), ['a'])


class F16MultivalueSize(SQETestCase):
    def test_not_multivalue_is_never_limited(self):
        validate_multivalue_size(False, ['x'] * (MAX_TRANSLATION_ALTERNATIVES + 5))

    def test_count_bva(self):
        validate_multivalue_size(True, ['x'] * MAX_TRANSLATION_ALTERNATIVES)
        with self.assertRaises(TranslationTextTooLongError):
            validate_multivalue_size(True, ['x'] * (MAX_TRANSLATION_ALTERNATIVES + 1))

    def test_total_length_bva(self):
        validate_multivalue_size(True, ['x' * (MAX_TRANSLATION_TOTAL_LENGTH // 2)] * 2)
        with self.assertRaises(TranslationTextTooLongError):
            validate_multivalue_size(True, ['x' * (MAX_TRANSLATION_TOTAL_LENGTH // 2), 'x' * (MAX_TRANSLATION_TOTAL_LENGTH // 2 + 1)])


class F21MaxLengthCheck(SQETestCase):
    def test_check_bva(self):
        check, u = MaxLengthCheck(), self.unit()
        for length, fails in ((19, False), (20, False), (21, True)):
            with self.subTest(length=length):
                assert check.check_target_params([self.HELLO], ['x' * length], u, 20) is fails

    def test_any_plural_form_can_fail(self):
        assert MaxLengthCheck().check_target_params(['a', 'b'], ['ok', 'x' * 21], self.unit(), 20) is True


class F03F04Serializer(SQETestCase):
    def test_blank_target_allowed_only_for_state_0(self):
        for state in (0, '0'):
            with self.subTest(state=state):
                s = UnitWriteSerializer(instance=self.unit(), data={'state': state, 'target': ['']}, partial=True)
                assert s.is_valid(), s.errors
        s = UnitWriteSerializer(instance=self.unit(), data={'state': 20, 'target': ['']}, partial=True)
        assert not s.is_valid() and 'target' in s.errors

    def test_non_dict_body_is_rejected(self):
        s = UnitWriteSerializer(instance=self.unit(), data=['not', 'a', 'dict'], partial=True)
        assert not s.is_valid() and 'non_field_errors' in s.errors

    def test_validate_target_uses_stored_text_rules(self):
        self.set_component(check_flags='max-length:20')
        s = UnitWriteSerializer(instance=self.unit())
        assert s.validate_target(['x' * 1200]) == ['x' * 1200]
        with self.assertRaises(TranslationTextTooLongError):
            s.validate_target(['x' * 1201])

    def test_validate_target_without_instance_skips_length(self):
        assert UnitWriteSerializer().validate_target(['x' * 50000]) == ['x' * 50000]

    def test_hard_limit_reported_as_field_error(self):
        self.set_component(check_flags='max-length:20')
        s = UnitWriteSerializer(instance=self.unit(), data={'state': 20, 'target': ['x' * 1201]}, partial=True)
        assert not s.is_valid()
        assert s.errors['target'] == ['Translation text too long!']
        with self.assertRaises(DRFValidationError):
            s.is_valid(raise_exception=True)
