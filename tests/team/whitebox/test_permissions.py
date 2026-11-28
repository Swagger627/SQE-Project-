"""BR-02 / BR-03 permission gates, white-box (F17 check_unit_review, F18 check_edit_approved, F19 check_can_edit,
F20 Translation.enable_review, F23 check_direct_editing, F24 check_enforced_2fa).

The functions are called directly with real users, teams, projects and components, so check_permission (F26, the
generic role engine) resolves real roles. Each Denied result is checked by its message, not only by falsiness.
"""

from django_otp.plugins.otp_totp.models import TOTPDevice

from weblate.auth.models import get_anonymous
from weblate.auth.permissions import (
    check_can_edit,
    check_direct_editing,
    check_edit_approved,
    check_enforced_2fa,
    check_unit_review,
)
from weblate.auth.models import User
from weblate.billing.models import Billing
from weblate.trans.models import Category, ContributorAgreement
from weblate.trans.tests.utils import create_test_billing
from weblate.utils.stats import CategoryLanguage, ProjectLanguage
from weblate.workspaces.models import Workspace

from sqe_base import SQETestCase

NO_SAVE = 'You do not have permission to save translations in this project.'


def reason(result):
    return getattr(result, 'reason', None)


class F24Enforced2FA(SQETestCase):
    def test_truth_table(self):
        bot = self.make_user('bot', 'Translate', is_bot=True)
        with_2fa = self.make_user('secure', 'Translate')
        TOTPDevice.objects.create(user=with_2fa, name='totp', confirmed=True)
        with_2fa = User.objects.get(pk=with_2fa.pk)
        assert check_enforced_2fa(self.translator, self.project) is True  # not enforced
        self.set_project(enforced_2fa=True)
        assert check_enforced_2fa(bot, self.project) is True  # bots are exempt
        assert check_enforced_2fa(with_2fa, self.project) is True
        assert check_enforced_2fa(self.translator, self.project) is False


class F20EnableReview(SQETestCase):
    def test_translation_review_flag(self):
        assert self.tr().enable_review is True
        self.set_project(translation_review=False)
        assert self.tr().enable_review is False

    def test_source_translation_uses_source_review(self):
        assert self.tr('en').enable_review is False  # source_review is off in the fixture
        self.set_project(source_review=True)
        assert self.tr('en').enable_review is True

    def test_workflow_setting_overrides_when_project_review_is_on(self):
        self.workflow(translation_review=False)
        assert self.tr().enable_review is False
        self.workflow(translation_review=True)
        assert self.tr().enable_review is True

    def test_workflow_setting_ignored_when_project_review_is_off(self):
        self.set_project(translation_review=False)
        self.workflow(translation_review=True)
        assert self.tr().enable_review is False


class F23DirectEditing(SQETestCase):
    def test_not_a_translation_object(self):
        assert check_direct_editing(self.translator, 'meta:unit.direct_edit', self.component) is True

    def test_unrestricted_language(self):
        assert check_direct_editing(self.translator, 'meta:unit.direct_edit', self.unit()) is True
        assert check_direct_editing(self.translator, 'meta:unit.direct_edit', ProjectLanguage(self.project, self.tr().language)) is True

    def test_restricted_language(self):
        self.workflow(restrict_direct_editing=True, enable_suggestions=True)
        admin = self.make_user('admin1', 'Administration')
        assert check_direct_editing(admin, 'meta:unit.direct_edit', self.tr()) is True  # unit.override
        denied = check_direct_editing(self.translator, 'meta:unit.direct_edit', self.unit())
        assert not denied and 'Add a suggestion instead.' in reason(denied)
        self.workflow(restrict_direct_editing=True, enable_suggestions=False)
        denied = check_direct_editing(self.translator, 'meta:unit.direct_edit', self.tr())
        assert not denied and 'Ask a project administrator for access.' in reason(denied)


class F19CheckCanEdit(SQETestCase):
    def test_object_types(self):
        category = Category.objects.create(project=self.project, name='Cat', slug='cat')
        self.set_component(category=category)  # language-scoped checks look at the category's components
        lang = self.tr().language
        for obj in (self.tr(), self.component, category, self.project, ProjectLanguage(self.project, lang),
                    CategoryLanguage(category, lang)):
            with self.subTest(obj=type(obj).__name__):
                assert check_can_edit(self.translator, 'unit.edit', obj)
        with self.assertRaises(TypeError):
            check_can_edit(self.translator, 'unit.edit', self.unit())  # units are resolved by F18, not here

    def test_email_required(self):
        User.objects.filter(pk=self.translator.pk).update(email='')
        denied = check_can_edit(User.objects.get(pk=self.translator.pk), 'unit.edit', self.tr())
        assert reason(denied) == 'Can not perform this operation without an e-mail address.'

    def test_enforced_2fa(self):
        self.set_project(enforced_2fa=True)
        denied = check_can_edit(self.translator, 'unit.edit', self.tr())
        assert reason(denied) == 'This project requires two-factor authentication; configure it in your profile.'

    def test_locked_component(self):
        self.set_component(locked=True)
        assert reason(check_can_edit(self.translator, 'unit.edit', self.tr())) == 'This translation is currently locked.'

    def test_contributor_agreement(self):
        self.set_component(agreement='I agree.')
        msg = 'Contributing to this translation requires agreeing to its contributor license agreement.'
        assert reason(check_can_edit(self.translator, 'unit.edit', self.tr())) == msg
        bot = self.make_user('bot', 'Translate', is_bot=True)
        assert check_can_edit(bot, 'unit.edit', self.tr())  # bots do not sign agreements
        ContributorAgreement.objects.create(user=self.translator, component=self.component)
        assert check_can_edit(User.objects.get(pk=self.translator.pk), 'unit.edit', self.tr())

    def test_explicit_limited_language_argument(self):
        assert check_can_edit(self.translator, 'unit.edit', self.tr(), allow_limited_without_language=False)

    def test_permission_denials(self):
        anonymous = get_anonymous()
        assert reason(check_can_edit(anonymous, 'unit.edit', self.tr())) == 'Sign in to save translations.'
        assert reason(check_can_edit(self.outsider, 'unit.edit', self.tr())) == NO_SAVE
        assert reason(check_can_edit(self.translator, 'unit.review', self.tr())) == 'You do not have permission to approve translations.'
        assert reason(check_can_edit(self.outsider, 'glossary.edit', self.tr())) == 'You do not have permission to edit glossary entries.'

    def test_restricted_component_denials(self):
        self.set_component(restricted=True)
        assert reason(check_can_edit(self.outsider, 'unit.review', self.tr())) == \
            'You do not have permission to approve translations in this restricted component.'
        assert reason(check_can_edit(self.outsider, 'unit.edit', self.tr())) == \
            'You do not have permission to save translations in this restricted component.'

    def test_template_translation_needs_template_permission(self):
        # a monolingual-style setup: the Czech file is declared as the template, so the cs translation is the template
        self.set_component(template='po/cs.po', file_format='po-mono')
        translation = self.tr()
        assert translation.is_template
        assert reason(check_can_edit(self.translator, 'unit.edit', translation)) == 'You do not have permission to edit source strings.'
        admin = self.make_user('admin1', 'Administration')
        assert check_can_edit(admin, 'unit.edit', self.tr())

    def test_direct_edit_restriction(self):
        self.workflow(restrict_direct_editing=True, enable_suggestions=True)
        denied = check_can_edit(self.translator, 'unit.edit', self.tr())
        assert not denied and 'Add a suggestion instead.' in reason(denied)
        assert check_can_edit(self.translator, 'unit.edit', self.tr(), direct_edit=False)

    def test_suggestion_voting(self):
        assert reason(check_can_edit(self.translator, 'suggestion.vote', self.tr(), is_vote=True)) == 'Suggestion voting is disabled.'
        self.set_component(suggestion_voting=True, suggestion_autoaccept=0)
        assert check_can_edit(self.translator, 'suggestion.vote', self.tr(), is_vote=True)
        assert check_can_edit(self.translator, 'unit.edit', self.tr())  # voting without auto-accept
        self.set_component(suggestion_voting=True, suggestion_autoaccept=2)
        assert reason(check_can_edit(self.translator, 'unit.edit', self.tr())) == \
            'This translation is configured for suggestion voting. Add a suggestion instead of saving a direct translation.'
        admin = self.make_user('admin1', 'Administration')
        assert check_can_edit(admin, 'unit.edit', self.tr())  # unit.override

    def test_unpaid_project(self):
        billing = create_test_billing(self.reviewer)
        self.set_project(workspace=billing.workspace)
        assert check_can_edit(self.translator, 'unit.edit', self.tr())  # paid billing
        Billing.objects.filter(pk=billing.pk).update(paid=False)
        self.set_project()
        assert reason(check_can_edit(self.translator, 'unit.edit', self.tr())) == 'Pay the bills to unlock this project.'


class F17CheckUnitReview(SQETestCase):
    def test_unit_and_translation(self):
        assert check_unit_review(self.reviewer, 'unit.review', self.unit())
        assert reason(check_unit_review(self.translator, 'unit.review', self.tr())) == 'You do not have permission to approve translations.'

    def test_read_only_translation(self):
        self.set_component(check_flags='read-only')
        assert reason(check_unit_review(self.reviewer, 'unit.review', self.tr())) == 'The translation is read-only.'

    def test_review_turned_off(self):
        self.set_project(translation_review=False)
        assert reason(check_unit_review(self.reviewer, 'unit.review', self.tr())) == 'Translation reviews are turned off.'
        source = self.tr('en')
        source.__dict__['is_readonly'] = False  # the source translation is read-only; reach the source-review message
        assert reason(check_unit_review(self.reviewer, 'unit.review', source)) == 'Source-string reviews are turned off.'

    def test_skip_enabled_goes_to_edit_gate(self):
        self.set_project(translation_review=False)
        assert check_unit_review(self.reviewer, 'unit.review', self.tr(), skip_enabled=True)

    def test_container_objects(self):
        category = Category.objects.create(project=self.project, name='Cat', slug='cat')
        self.set_component(category=category)  # language-scoped checks look at the category's components
        lang = self.tr().language
        for obj in (self.component, ProjectLanguage(self.project, lang), category, CategoryLanguage(category, lang), self.project):
            with self.subTest(obj=type(obj).__name__):
                assert check_unit_review(self.reviewer, 'unit.review', obj)
        self.set_project(translation_review=False)
        assert reason(check_unit_review(self.reviewer, 'unit.review', self.project)) == 'Reviewing is turned off.'
        self.set_project(source_review=True)
        assert check_unit_review(self.reviewer, 'unit.review', self.project)

    def test_workspace(self):
        workspace = Workspace.objects.create(name='WS')
        self.set_project(workspace=workspace)
        assert check_unit_review(User.objects.get(pk=self.reviewer.pk), 'unit.review', workspace) is True
        assert check_unit_review(User.objects.get(pk=self.outsider.pk), 'unit.review', workspace) is False


class F18CheckEditApproved(SQETestCase):
    def test_read_only_unit_messages(self):
        unit = self.set_unit(self.unit(), 'Ahoj', 100)
        assert reason(check_edit_approved(self.translator, 'unit.edit', unit)) == 'The string is read-only.'
        source = self.unit(language='en')
        self.set_unit(source, source.target, 10)  # source string needs editing -> not translated
        unit = self.set_unit(self.unit(), 'Ahoj', 100)
        assert reason(check_edit_approved(self.translator, 'unit.edit', unit)) == 'The source string needs review.'

    def test_read_only_translation(self):
        self.set_component(check_flags='read-only')
        assert reason(check_edit_approved(self.translator, 'unit.edit', self.tr())) == 'The translation is read-only.'

    def test_containers_and_workspace(self):
        assert check_edit_approved(self.translator, 'unit.edit', self.component)
        assert check_edit_approved(self.translator, 'unit.edit', self.project)
        assert check_edit_approved(self.translator, 'unit.edit', self.tr(), allow_limited_without_language=True)
        workspace = Workspace.objects.create(name='WS')
        self.set_project(workspace=workspace)
        assert check_edit_approved(User.objects.get(pk=self.translator.pk), 'unit.edit', workspace) is True
        assert check_edit_approved(User.objects.get(pk=self.outsider.pk), 'unit.edit', workspace) is False

    def test_glossary_component_uses_glossary_permission(self):
        self.set_component(is_glossary=True)
        assert reason(check_edit_approved(self.outsider, 'unit.edit', self.tr())) == 'You do not have permission to edit glossary entries.'
        assert reason(check_edit_approved(self.outsider, 'unit.edit', self.component)) == 'You do not have permission to edit glossary entries.'
