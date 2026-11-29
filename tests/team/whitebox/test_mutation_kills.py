"""Tests added after mutation run 1 to kill the surviving mutants that were classified as killable
(docs/white-box-testing.md section 7). Each test names the survivor it targets; all assertions describe the real,
intended behaviour of the unmutated source and pass on it.

Rule used for "killable": some input allowed by the function's interface (its parameters) and by Weblate's own data
validation must tell the mutant apart. Every state below is reached through Weblate's normal code (model save,
serializers, create_anonymous) or is a value Weblate itself stores; none needs data that Weblate's validation
forbids. Survivors that only differ on forbidden data are equivalent (test_mutation_equivalents.py).
"""

from django.test import override_settings

from weblate.api.serializers import UnitWriteSerializer
from weblate.auth.models import Group, TeamMembership, User, get_anonymous
from weblate.auth.permissions import check_can_edit, check_edit_approved
from weblate.auth.utils import create_anonymous
from weblate.trans.models import Component
from weblate.trans.util import join_plural
from weblate.trans.validators import (
    MAX_TRANSLATION_ALTERNATIVES,
    TranslationTextTooLongError,
    validate_translation_text_change,
    validate_translation_text_length,
)
from weblate.utils.state import STATE_APPROVED, STATE_TRANSLATED

from sqe_base import SQETestCase


class ValidatorsKills(SQETestCase):
    def setUp(self):
        super().setUp()
        self.set_component(check_flags='max-length:20')  # H = 1200

    def multivalue_unit(self):
        self.set_component(file_format='tbx')  # TBX glossaries store several alternatives per string
        return self.unit()

    def test_v_add_alternative_only_when_requested(self):
        # kills `if not add_alternative` (L82). The editor form calls F14 with allow_stored=True (forms.py L904):
        # re-saving a string that already has the maximum 100 alternatives is allowed; adding one more is not.
        stored = [f'term {i}' for i in range(MAX_TRANSLATION_ALTERNATIVES)]
        u = self.set_unit(self.multivalue_unit(), join_plural(stored), STATE_TRANSLATED)
        validate_translation_text_length(u, list(stored), allow_stored=True)
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_length(u, list(stored), add_alternative=True, allow_stored=True)

    def test_v_new_text_sorting_before_old_text_is_still_checked(self):
        # kills `new_target < old_target` and `<=` (L109): a too-long text that sorts before the stored one
        with self.assertRaises(TranslationTextTooLongError):
            validate_translation_text_change(self.unit(), ['a' * 1201], ['b'])

    def test_v_more_alternatives_of_stored_text_checked_by_count(self):
        # kills `len(new) < len(old)` (L113). API request on an untranslated TBX string: 101 empty alternatives with
        # state 0 (blank text is allowed for state 0, F03). Nothing is added and nothing grows, so only the count
        # check (L113-114) refuses it, in the serializer (F04), before the view.
        u = self.multivalue_unit()
        s = UnitWriteSerializer(instance=u, data={'state': 0, 'target': [''] * (MAX_TRANSLATION_ALTERNATIVES + 1)}, partial=True)
        assert not s.is_valid()
        assert s.errors['target'] == ['Translation text too long!']

    def test_v_fewer_alternatives_of_stored_text_not_rechecked(self):
        # kills `len(new) != len(old)` and `is not` (L113). Stored text from the repository is intentionally not
        # limited (F15 docstring); removing alternatives from an over-limit string must still be possible.
        u = self.multivalue_unit()
        validate_translation_text_change(u, ['a'] * 120, ['a'] * 150)

    def test_v_shrinking_total_not_rechecked(self):
        # kills `sum(new) != sum(old)` (L119): the stored total is above the aggregate limit; removing text is allowed
        u = self.multivalue_unit()
        big_a, big_b = 'a' * 60_000, 'b' * 60_000
        validate_translation_text_change(u, [big_a, big_b], [big_a, big_b, 'c'])


class PermissionsKills(SQETestCase):
    def test_p_direct_edit_is_a_registered_permission(self):
        # kills RemoveDecorator on @register_perm("meta:unit.direct_edit") (L263): has_perm must use F23
        assert User.objects.get(pk=self.translator.pk).has_perm('meta:unit.direct_edit', self.tr())
        self.workflow(restrict_direct_editing=True, enable_suggestions=True)
        denied = User.objects.get(pk=self.translator.pk).has_perm('meta:unit.direct_edit', self.tr())
        assert not denied and 'Add a suggestion instead.' in denied.reason

    def test_p_explicit_limited_language_argument_is_respected(self):
        # kills `allow_limited_without_language is not None` and `not (… is None)` (L700). The parameter is part of
        # F19's (and F18's) interface; no current Weblate caller passes it explicitly, so this mutant is latent.
        # A member limited to Czech, checked on the component (no language) with limited memberships accepted.
        membership = TeamMembership.objects.get(user=self.translator, group__name='Translate', group__defining_project=self.project)
        membership.limit_languages.add(self.tr().language)
        user = User.objects.get(pk=self.translator.pk)
        assert check_can_edit(user, 'unit.edit', self.component, allow_limited_without_language=True)
        assert not check_can_edit(user, 'unit.edit', self.component)  # default for a component: limited membership refused

    def test_p_vote_check_on_component(self):
        # kills dropping `translation` from `is_vote and translation and not suggestion_voting` (L751). F19 accepts a
        # Component with is_vote=True; today's only vote caller (check_suggestion_vote) passes translations (latent).
        assert check_can_edit(self.translator, 'suggestion.vote', self.component, is_vote=True)

    def test_p_autoaccept_threshold_one(self):
        # kills `suggestion_autoaccept > 1` (L757): auto-accept after a single vote already blocks direct saving
        self.set_component(suggestion_voting=True, suggestion_autoaccept=2)
        denied = check_can_edit(self.translator, 'unit.edit', self.tr())
        assert not denied and 'configured for suggestion voting' in denied.reason

    def test_p_configured_anonymous_account_without_email_is_asked_to_sign_in(self):
        # kills dropping `user.is_authenticated` from the e-mail check (L668). Weblate stores accounts without an
        # e-mail as NULL (User.save, auth/models.py L1061-1062). If ANONYMOUS_USER_NAME names such an existing,
        # inactive account, Weblate's create_anonymous keeps its fields (auth/utils.py L339-369), so the anonymous
        # user has no e-mail. An anonymous visitor must still be asked to sign in, not to add an e-mail address.
        User.objects.create(username='guest', email=None, is_active=False, full_name='Guest')
        try:
            with override_settings(ANONYMOUS_USER_NAME='guest'):
                create_anonymous(User, Group, update=True)
                get_anonymous.cache_clear()
                anonymous = get_anonymous()
                assert (anonymous.is_authenticated, anonymous.email) == (False, None)
                assert check_can_edit(anonymous, 'unit.edit', self.tr()).reason == 'Sign in to save translations.'
        finally:
            get_anonymous.cache_clear()

    def test_p_refusal_on_objects_without_component(self):
        # kills dropping `component and` from `component and component.restricted` (L713)
        assert check_can_edit(self.outsider, 'unit.edit', self.project).reason == \
            'You do not have permission to save translations in this project.'

    def test_p_vote_allowed_when_auto_accept_is_configured(self):
        # kills dropping `not is_vote` (L754): voting itself is allowed on a voting translation with auto-accept
        self.set_component(suggestion_voting=True, suggestion_autoaccept=2)
        assert check_can_edit(self.translator, 'suggestion.vote', self.tr(), is_vote=True)

    def test_p_denial_message_for_permissions_sorting_after_unit_review(self):
        # kills `permission >= "unit.review"` (L714, L725): Weblate also checks "unit.template" (L924) through F19
        save = 'You do not have permission to save translations in this project.'
        assert check_can_edit(self.outsider, 'unit.template', self.tr()).reason == save
        self.set_component(restricted=True)
        assert check_can_edit(self.outsider, 'unit.template', self.tr()).reason == \
            'You do not have permission to save translations in this restricted component.'

    def test_p_approved_unit_in_read_only_translation_reports_read_only(self):
        # kills skip_enabled=False in F18's C3 (L848). Setting the read-only flag through a normal component save
        # leaves already approved units at state 30 while the translation becomes read-only (checked in the audit).
        self.set_unit(self.unit(), 'Ahoj\n', STATE_APPROVED)
        component = Component.objects.get(pk=self.component.pk)
        component.check_flags = 'read-only'
        component.save()
        unit = self.unit()
        assert (unit.state, unit.translation.is_readonly) == (STATE_APPROVED, True)
        denied = check_edit_approved(User.objects.get(pk=self.reviewer.pk), 'unit.edit', unit)
        assert not denied and denied.reason == 'The translation is read-only.'
