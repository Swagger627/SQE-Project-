"""W1/W2 save path, white-box: F09 Unit.translate, F10 prepare_translation_update, F11 validate_review_state,
F22 Unit.save_backend, F25 Unit.adjust_plurals.

Most tests use Weblate's fixture (SQETestCase). Propagation, monolingual templates and file-format parameters need
real repositories, so RepoSaveTests uses Weblate's ViewTestCase with its bundled test repositories.
"""

from unittest import mock

from django.core.exceptions import ValidationError
from django.db import transaction

from weblate.trans.actions import ActionEvents
from weblate.trans.models import Change, PendingUnitChange, Unit
from weblate.trans.tests.test_views import ViewTestCase
from weblate.trans.validators import TranslationTextTooLongError
from weblate.utils.state import (
    STATE_APPROVED,
    STATE_EMPTY,
    STATE_FUZZY,
    STATE_NEEDS_REWRITING,
    STATE_READONLY,
    STATE_TRANSLATED,
)

from sqe_base import DC02_FIXED, SQETestCase

STALE = ('The review state of this string has changed from Waiting for review to Needs editing while you were editing it. '
         'Reload the editor and review your changes before saving.')


def fresh(unit):
    return Unit.objects.get(pk=unit.pk)


class F25AdjustPlurals(SQETestCase):
    def test_non_plural_unit_keeps_one_form(self):
        assert self.unit().adjust_plurals(['a', 'b']) == ['a']

    def test_plural_unit_pads_and_trims_to_language_plurals(self):
        unit = self.unit(self.PLURAL)  # Czech: 3 plural forms
        assert unit.adjust_plurals(['a']) == ['a', '', '']
        assert unit.adjust_plurals(['a', 'b', 'c', 'd']) == ['a', 'b', 'c']
        values = ['a', 'b', 'c']
        assert unit.adjust_plurals(values) is values  # already right: returned unchanged

    def test_explicit_plural_count(self):
        assert self.unit(self.PLURAL).adjust_plurals(['a'], plurals=2) == ['a', '']


class F11ValidateReviewState(SQETestCase):
    def test_same_state_passes(self):
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_TRANSLATED)
        assert unit.validate_review_state(STATE_TRANSLATED) is None

    def test_changed_state_is_refused_with_review_labels(self):
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_FUZZY)
        with self.assertRaises(ValidationError) as err:
            unit.validate_review_state(STATE_TRANSLATED)
        assert err.exception.messages == [STALE]

    def test_labels_without_review(self):
        self.set_project(translation_review=False)
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_FUZZY)
        with self.assertRaises(ValidationError) as err:
            unit.validate_review_state(STATE_TRANSLATED)
        assert 'changed from Translated to Needs editing' in err.exception.messages[0]


class F10PrepareTranslationUpdate(SQETestCase):
    def test_lock_and_defaults(self):
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_TRANSLATED)
        unit.prepare_translation_update(select_for_update=True, expected_source_hash=None, expected_state=None)
        assert unit.old_unit['target'] == 'Ahoj' and unit.old_unit['state'] == STATE_TRANSLATED

    def test_without_lock_uses_the_instance(self):
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_TRANSLATED)
        unit.target = 'changed in memory'
        unit.prepare_translation_update(select_for_update=False, expected_source_hash=None, expected_state=None)
        assert unit.old_unit['target'] == 'changed in memory'

    def test_stale_expected_state(self):
        unit = self.set_unit(self.unit(), 'Ahoj', STATE_FUZZY)
        with self.assertRaises(ValidationError) as err:
            unit.prepare_translation_update(select_for_update=True, expected_source_hash=None, expected_state=STATE_TRANSLATED)
        assert err.exception.messages == [STALE]
        unit.prepare_translation_update(select_for_update=True, expected_source_hash=None, expected_state=STATE_FUZZY)

    def test_translation_parent_conflicts(self):
        unit = self.unit()
        Unit.objects.filter(pk=unit.pk).update(details={'translation_parent': {}})
        unit = fresh(unit)
        good = unit.edit_content_hash
        unit.prepare_translation_update(select_for_update=True, expected_source_hash=good, expected_state=None)
        with self.assertRaises(ValidationError) as err:
            fresh(unit).prepare_translation_update(select_for_update=True, expected_source_hash=good + 1, expected_state=None)
        assert err.exception.messages == ['The source string has changed meanwhile. Please check your changes.']
        Unit.objects.filter(pk=unit.pk).update(details={'translation_parent': {'missing': 'gone'}})
        with self.assertRaises(ValidationError):
            fresh(unit).prepare_translation_update(select_for_update=True, expected_source_hash=None, expected_state=None)

    def test_disk_identity_refreshes_source(self):
        unit = self.unit()
        Unit.objects.filter(pk=unit.pk).update(details={'disk_identity': 'x'}, source='Changed source')
        unit.prepare_translation_update(select_for_update=True, expected_source_hash=None, expected_state=None)
        assert unit.source == 'Changed source' and unit.details == {'disk_identity': 'x'}


class F09Translate(SQETestCase):
    def test_simple_string_saved_with_autofix(self):
        unit = self.unit()
        assert unit.translate(self.translator, 'Ahoj světe!', STATE_TRANSLATED) is True
        stored = fresh(unit)
        assert (stored.target, stored.state, stored.original_state) == ('Ahoj světe!\n', STATE_TRANSLATED, STATE_TRANSLATED)
        assert unit.fixups  # the trailing newline was added to match the source (autofix)

    def test_control_characters_removed(self):
        unit = self.unit()
        unit.translate(self.translator, 'Ahoj\x07 světe!\n', STATE_TRANSLATED)
        assert fresh(unit).target == 'Ahoj světe!\n'

    def test_empty_text_stores_empty_state(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        unit.translate(self.translator, '', STATE_TRANSLATED)
        assert (fresh(unit).target, fresh(unit).state) == ('', STATE_EMPTY)

    def test_plural_list_is_adjusted(self):
        unit = self.unit(self.PLURAL)
        unit.translate(self.translator, ['jeden', 'dva'], STATE_TRANSLATED)
        assert fresh(unit).get_target_plurals() == ['jeden\n', 'dva\n', '']  # autofix copies the source's trailing newline

    def test_add_alternative(self):
        unit = self.unit()
        unit.translate(self.translator, ['Ahoj\n'], STATE_TRANSLATED, add_alternative=True)
        assert fresh(unit).target == 'Ahoj\n'  # non-multivalue: the extra empty form is trimmed by the plural count

    def test_multivalue_drops_empty_alternatives(self):
        self.set_component(file_format='tbx')
        unit = self.unit()
        unit.translate(self.translator, ['Ahoj', '', 'Nazdar'], STATE_TRANSLATED)
        assert fresh(unit).get_target_plurals() == ['Ahoj\n', 'Nazdar\n']  # empties dropped; autofix adds the newline
        unit = fresh(unit)
        unit.translate(self.translator, ['', ''], STATE_TRANSLATED)
        assert (fresh(unit).target, fresh(unit).state) == ('', STATE_EMPTY)

    def test_hard_limit_and_skipping_validation(self):
        self.set_component(check_flags='max-length:20')
        unit = self.unit()
        with self.assertRaises(TranslationTextTooLongError):
            unit.translate(self.translator, 'x' * 1201, STATE_TRANSLATED)
        assert fresh(unit).target == ''
        assert fresh(unit).translate(self.translator, 'x' * 1201 + '\n', STATE_TRANSLATED, validate_length=False)

    def test_read_only_state_original_state(self):
        # translate() skips `original_state = state` for STATE_READONLY (L3380-3383, used by the read-only add-on),
        # but save_backend() then sets original_state = state unconditionally (L2644). Observed result: both 100.
        # Defect DC-02 (test_dc02.py). Pinned release: both 100. Patched application (DC-02 fixed): the earlier 20 is kept.
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        unit.translate(self.translator, 'Ahoj\n', STATE_READONLY)
        stored = fresh(unit)
        assert (stored.state, stored.original_state) == (STATE_READONLY, STATE_TRANSLATED if DC02_FIXED else STATE_READONLY)
        # On an unchanged save, save_backend returns before L2644, so the preserved value is visible in memory:
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_READONLY)
        Unit.objects.filter(pk=unit.pk).update(original_state=STATE_TRANSLATED)
        unit = fresh(unit)
        assert unit.translate(self.translator, 'Ahoj\n', STATE_READONLY) is False
        assert unit.original_state == STATE_TRANSLATED

    def test_automatic_translation_flag(self):
        unit = self.unit()
        unit.translate(self.translator, 'Ahoj\n', STATE_TRANSLATED, change_action=ActionEvents.AUTO)
        assert fresh(unit).automatically_translated is True

    def test_tbx_terms_are_reconciled(self):
        unit = self.unit()
        Unit.objects.filter(pk=unit.pk).update(details={'tbx_terms': {'target': []}})
        unit = fresh(unit)
        unit.translate(self.translator, 'Ahoj\n', STATE_TRANSLATED)
        assert 'tbx_terms' in fresh(unit).details

    def test_enforced_check_reverts_to_needs_rewriting(self):
        self.set_component(check_flags='max-length:20', enforced_checks=['max-length'], inherit_enforced_checks=False)
        unit = self.unit()
        assert unit.translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED)
        stored = fresh(unit)
        assert (stored.state, stored.original_state) == (STATE_NEEDS_REWRITING, STATE_NEEDS_REWRITING)
        assert Change.objects.filter(unit=unit, action=ActionEvents.ENFORCED_CHECK).exists()
        assert PendingUnitChange.objects.filter(unit=unit).latest('pk').state == STATE_NEEDS_REWRITING

    def test_enforced_check_on_unchanged_text_stores_pending_change(self):
        self.set_component(check_flags='max-length:20')
        unit = self.unit()
        unit.translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED)  # stored while the check is not enforced
        PendingUnitChange.objects.filter(unit=unit).delete()
        self.set_component(enforced_checks=['max-length'], inherit_enforced_checks=False)
        unit = fresh(unit)
        assert unit.translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED) is True  # nothing changed, but reverted
        assert fresh(unit).state == STATE_NEEDS_REWRITING
        assert PendingUnitChange.objects.filter(unit=unit).exists()

    def test_enforced_check_guard_for_missing_pending_change(self):
        # Defensive guard (L3423-3426): save_backend always records a pending change when it saves. Fault injection:
        # a save_backend that reports "saved" without recording one must make translate() fail loudly.
        self.set_component(check_flags='max-length:20')
        self.unit().translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED)  # failing check stored, not enforced yet
        self.set_component(enforced_checks=['max-length'], inherit_enforced_checks=False)
        unit = self.unit()
        with mock.patch.object(Unit, 'save_backend', return_value=True):
            with self.assertRaisesMessage(ValueError, 'pending unit change is not set'):
                unit.translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED)

    def test_enforced_check_in_batch_update_defers_pending_change(self):
        self.set_component(check_flags='max-length:20', enforced_checks=['max-length'], inherit_enforced_checks=False)
        unit = self.unit()
        unit.is_batch_update = True  # set by Unit.update_from_unit during file imports
        unit.translate(self.translator, 'x' * 21 + '\n', STATE_TRANSLATED)
        pending = unit.translation.pending_unit_changes
        assert len(pending) == 1 and pending[0].pk is None and pending[0].state == STATE_NEEDS_REWRITING
        assert len(unit.translation.update_changes) == 1


class F22SaveBackend(SQETestCase):
    def test_identical_save_returns_false_and_records_nothing(self):
        unit = self.unit()
        unit.translate(self.translator, 'Ahoj\n', STATE_TRANSLATED)
        changes = Change.objects.filter(unit=unit).count()
        assert fresh(unit).translate(self.translator, 'Ahoj\n', STATE_TRANSLATED) is False
        assert Change.objects.filter(unit=unit).count() == changes

    def test_each_compared_field_counts_as_a_change(self):
        unit = self.unit()
        unit.translate(self.translator, 'Ahoj\n', STATE_TRANSLATED)
        assert fresh(unit).translate(self.translator, 'Ahoj\n', STATE_APPROVED) is True  # state only
        assert fresh(unit).translate(self.translator, 'Nazdar\n', STATE_APPROVED) is True  # text only
        assert fresh(unit).translate(self.translator, 'Nazdar\n', STATE_APPROVED, change_action=ActionEvents.AUTO) is True
        unit = fresh(unit)
        with transaction.atomic():
            unit.store_old_unit(unit)
            unit.explanation = 'new explanation'
            assert unit.save_backend(self.translator, propagate=False) is True  # explanation only

    def test_state_normalisation(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        with transaction.atomic():
            unit.store_old_unit(unit)
            unit.target, unit.state = '', STATE_TRANSLATED  # translated without text -> empty
            unit.save_backend(self.translator, propagate=False)
        assert fresh(unit).state == STATE_EMPTY
        unit = fresh(unit)
        with transaction.atomic():
            unit.store_old_unit(unit)
            unit.target, unit.state = 'Ahoj\n', STATE_EMPTY  # text with the empty state -> translated
            unit.save_backend(self.translator, propagate=False)
        assert fresh(unit).state == STATE_TRANSLATED

    def test_source_unit_edit_updates_source(self):
        unit = self.unit(language='en')
        unit.translate(self.reviewer, 'Hello, SQE!\n', STATE_TRANSLATED)
        assert fresh(unit).source == 'Hello, SQE!\n'

    def test_source_unit_with_intermediate_keeps_source(self):
        self.set_component(intermediate='po/intermediate.po')
        unit = self.unit(language='en')
        unit.translate(self.reviewer, 'Hello, SQE!\n', STATE_TRANSLATED)
        assert fresh(unit).source == self.HELLO

    def test_details_saved_with_tbx_terms(self):
        unit = self.unit()
        Unit.objects.filter(pk=unit.pk).update(details={'tbx_terms': {'target': []}})
        unit = fresh(unit)
        unit.translate(self.translator, 'Ahoj\n', STATE_TRANSLATED)
        assert fresh(unit).details.get('tbx_terms') is not None


class RepoSaveTests(ViewTestCase):
    """Cases that need real repositories (Weblate's bundled test repositories)."""

    def test_propagation_to_another_component(self):
        other = self.create_po(name='Second', slug='second', project=self.project)
        unit = self.get_unit()
        assert unit.translate(self.user, 'Ahoj světe!\n', STATE_TRANSLATED)
        target = other.translation_set.get(language__code='cs').unit_set.get(source='Hello, world!\n')
        assert target.target == 'Ahoj světe!\n'
        # repeating the save: nothing changed locally, but propagation still reports work only when it changes
        assert self.get_unit().translate(self.user, 'Ahoj světe!\n', STATE_TRANSLATED) is False

    def test_propagation_counts_as_change(self):
        other = self.create_po(name='Second', slug='second', project=self.project)
        other_unit = other.translation_set.get(language__code='cs').unit_set.get(source='Hello, world!\n')
        other_unit.translate(self.user, 'Jiný překlad\n', STATE_TRANSLATED, propagate=False)
        unit = self.get_unit()
        unit.translate(self.user, 'Ahoj\n', STATE_TRANSLATED, propagate=False)
        # same text and state locally, but the other component differs -> propagated -> saved
        assert self.get_unit().translate(self.user, 'Ahoj\n', STATE_TRANSLATED) is True
        assert Unit.objects.get(pk=other_unit.pk).target == 'Ahoj\n'

    def test_template_edit_updates_source_units(self):
        component = self.create_po_mono(name='Mono', slug='mono', project=self.project)
        template = component.translation_set.get(language_code='en')
        assert template.is_template
        unit = template.unit_set.get(context='hello')
        assert unit.translate(self.user, 'Hello, SQE!\n', STATE_TRANSLATED)
        cs_unit = component.translation_set.get(language_code='cs').unit_set.get(context='hello')
        assert cs_unit.source == 'Hello, SQE!\n'

    def test_dos_line_endings(self):
        self.component.file_format_params = {**(self.component.file_format_params or {}), 'dos_eol': True}
        self.component.save(update_fields=['file_format_params'])
        unit = Unit.objects.get(pk=self.get_unit().pk)
        unit.translate(self.user, 'Ahoj\nsvěte\n', STATE_TRANSLATED)
        assert Unit.objects.get(pk=unit.pk).target == 'Ahoj\r\nsvěte\r\n'
