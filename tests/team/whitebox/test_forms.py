"""Browser editor form, white-box: F07 TranslationForm.__init__ and F08 TranslationForm.clean (BR-01..BR-04, FR-12).

The real form is built for a real unit and user and validated with the data the editor posts.
"""

from django import forms

from weblate.trans.forms import TranslationForm
from weblate.trans.models import Unit
from weblate.utils.hash import hash_to_checksum
from weblate.utils.state import (
    STATE_APPROVED,
    STATE_EMPTY,
    STATE_FUZZY,
    STATE_NEEDS_CHECKING,
    STATE_NEEDS_REWRITING,
    STATE_READONLY,
    STATE_TRANSLATED,
)

from sqe_base import SQETestCase


def post_data(unit, target, **extra):
    data = {'checksum': unit.checksum, 'contentsum': hash_to_checksum(unit.edit_content_hash),
            'translationsum': hash_to_checksum(unit.get_target_hash()), 'initial_state': str(unit.state),
            'target_0': target}
    data.update(extra)
    return data


def choices(form):
    return [int(value) for value, _ in form.fields['review'].choices]


class F07FormInit(SQETestCase):
    def test_read_only_unit(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_READONLY)
        form = TranslationForm(self.reviewer, unit)
        assert form.fields['target'].widget.attrs['readonly'] == 1
        assert isinstance(form.fields['fuzzy'].widget, forms.HiddenInput)
        assert choices(form) == [STATE_READONLY]

    def test_state_dependent_choices(self):
        cases = {STATE_NEEDS_CHECKING: ([STATE_NEEDS_CHECKING, STATE_TRANSLATED, STATE_APPROVED], 'Needs editing (Needs checking)'),
                 STATE_NEEDS_REWRITING: ([STATE_NEEDS_REWRITING, STATE_TRANSLATED, STATE_APPROVED], 'Needs editing (Needs rewriting)'),
                 STATE_TRANSLATED: ([STATE_FUZZY, STATE_TRANSLATED, STATE_APPROVED], 'Needs editing')}
        for state, (expected, label) in cases.items():
            with self.subTest(state=state):
                form = TranslationForm(self.reviewer, self.set_unit(self.unit(), 'Ahoj\n', state))
                assert choices(form) == expected
                assert str(form.fields['fuzzy'].label) == label

    def test_user_without_edit_permission(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        form = TranslationForm(self.outsider, unit)
        assert choices(form) == [STATE_TRANSLATED] and form.fields['review'].disabled
        assert isinstance(form.fields['fuzzy'].widget, forms.HiddenInput)

    def test_translator_sees_fuzzy_checkbox_reviewer_sees_review_radios(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        translator_form = TranslationForm(self.translator, unit)
        assert isinstance(translator_form.fields['review'].widget, forms.HiddenInput)
        assert not isinstance(translator_form.fields['fuzzy'].widget, forms.HiddenInput)
        reviewer_form = TranslationForm(self.reviewer, unit)
        assert isinstance(reviewer_form.fields['fuzzy'].widget, forms.HiddenInput)
        assert not isinstance(reviewer_form.fields['review'].widget, forms.HiddenInput)

    def test_bound_form_accepts_empty_state(self):
        unit = self.unit()
        form = TranslationForm(self.translator, unit, post_data(unit, ''))
        assert STATE_EMPTY in choices(form)

    def test_glossary_explanation_labels(self):
        assert isinstance(TranslationForm(self.translator, self.unit()).fields['explanation'].widget, forms.HiddenInput)
        self.set_component(is_glossary=True)
        assert str(TranslationForm(self.translator, self.unit()).fields['explanation'].label) == 'Translation explanation'
        assert str(TranslationForm(self.reviewer, self.unit(language='en')).fields['explanation'].label) == 'Source string explanation'


class F08FormClean(SQETestCase):
    def form(self, user, unit, target, **extra):
        form = TranslationForm(user, unit, post_data(unit, target, **extra))
        form.is_valid()
        return form

    def test_missing_required_field_stops_early(self):
        unit = self.unit()
        data = post_data(unit, 'Ahoj\n')
        del data['contentsum']
        form = TranslationForm(self.translator, unit, data)
        assert not form.is_valid() and 'contentsum' in form.errors and 'state' not in form.cleaned_data

    def test_translator_save_states(self):
        unit = self.unit()
        assert self.form(self.translator, unit, 'Ahoj\n').cleaned_data['state'] == STATE_TRANSLATED
        assert self.form(self.translator, unit, 'Ahoj\n', fuzzy='on').cleaned_data['state'] == STATE_FUZZY

    def test_fuzzy_keeps_existing_fuzzy_state(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_NEEDS_REWRITING)
        assert self.form(self.translator, unit, 'Ahoj\n', fuzzy='on').cleaned_data['state'] == STATE_NEEDS_REWRITING

    def test_reviewer_choices(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        assert self.form(self.reviewer, unit, 'Ahoj\n', review=str(STATE_APPROVED)).cleaned_data['state'] == STATE_APPROVED
        assert self.form(self.reviewer, unit, 'Ahoj\n', review=str(STATE_FUZZY)).cleaned_data['state'] == STATE_FUZZY
        rewriting = self.set_unit(self.unit(), 'Ahoj\n', STATE_NEEDS_REWRITING)
        assert self.form(self.reviewer, rewriting, 'Ahoj\n', review=str(STATE_NEEDS_REWRITING)).cleaned_data['state'] == STATE_NEEDS_REWRITING

    def test_translator_cannot_choose_approved(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        # review is not available to a translator: the radio value is ignored and the saved state is Translated
        assert self.form(self.translator, unit, 'Ahoj\n', review=str(STATE_APPROVED)).cleaned_data['state'] == STATE_TRANSLATED

    def test_source_changed_meanwhile(self):
        unit = self.unit()
        form = self.form(self.translator, unit, 'Ahoj\n', contentsum=hash_to_checksum(unit.edit_content_hash + 1))
        assert form.non_field_errors() == ['The source string has changed meanwhile. Please check your changes.']

    def test_translation_changed_meanwhile_by_someone_else(self):
        unit = self.unit()
        data = post_data(unit, 'Ahoj\n')
        self.unit().translate(self.reviewer, 'Jiný\n', STATE_TRANSLATED)  # another user saves first
        form = TranslationForm(self.translator, Unit.objects.get(pk=unit.pk), data)
        assert not form.is_valid()
        assert 'The translation of the string has changed meanwhile. Please check your changes.' in form.non_field_errors()

    def test_repeated_edit_by_same_author_allowed(self):
        unit = self.unit()
        data = post_data(unit, 'Ahoj znovu\n')
        self.unit().translate(self.translator, 'Ahoj\n', STATE_TRANSLATED)  # the same user saved meanwhile
        unit = Unit.objects.get(pk=unit.pk)
        data['initial_state'] = str(unit.state)
        form = TranslationForm(self.translator, unit, data)
        assert form.is_valid(), form.errors

    def test_stale_review_state_refused_but_not_for_suggestions(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        data = post_data(unit, 'Ahoj\n')
        unit = self.set_unit(unit, 'Ahoj\n', STATE_FUZZY)  # a reviewer sent it back meanwhile
        form = TranslationForm(self.translator, unit, data)
        assert not form.is_valid()
        assert any('has changed from Waiting for review to Needs editing' in e for e in form.non_field_errors())
        assert 'review' not in form.errors  # the invalid-choice error is replaced by the conflict message
        form = TranslationForm(self.translator, unit, {**data, 'suggest': '1'})
        assert form.is_valid(), form.errors

    def test_length_limits(self):
        self.set_component(check_flags='max-length:20')
        unit = self.unit()
        assert self.form(self.translator, unit, 'x' * 1200).is_valid()
        form = self.form(self.translator, unit, 'x' * 1201)
        assert 'Translation text too long!' in form.non_field_errors()
        form = self.form(self.translator, unit, 'x' * 1201, add_alternative='1')
        assert 'Translation text too long!' in form.non_field_errors()
