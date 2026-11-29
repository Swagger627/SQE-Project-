"""Shared base for the white-box tests: Weblate's own fixture (simple-project.json) plus our roles.

The fixture has one project/component with Czech (3 plural forms), German and Italian translations and a read-only
source translation. setUp makes the project private with translation review on (like the SQE application fixture)
and creates three users with real Weblate teams:

    translator  team "Translate" (role Translate)
    reviewer    team "Review"    (role Review strings)
    outsider    no team (no access to the private project)

Everything runs inside Django TestCase transactions on the throwaway test database, so nothing persists.
"""

import os

from django.core.cache import cache

from weblate.auth.models import User
from weblate.trans.models import Project, Translation, Unit
from weblate.trans.models.workflow import WorkflowSetting
from weblate.trans.tests.test_views import FixtureTestCase

# Application under test: 'pinned' = upstream/weblate exactly as released (default, every local run and the CI gates);
# 'patched' = pinned Weblate plus the team's reviewed fixes in patches/weblate/ (CI job "Patched application",
# scripts/ci/ci.sh patched). Only tests of a defect the team decided to fix depend on it.
APPLICATION = os.environ.get('SQE_APPLICATION', 'pinned')
if APPLICATION not in ('pinned', 'patched'):
    raise RuntimeError(f'SQE_APPLICATION must be pinned or patched, not {APPLICATION!r}')
DC02_FIXED = APPLICATION == 'patched'


class SQETestCase(FixtureTestCase):
    HELLO = 'Hello, world!\n'
    PLURAL = 'Orangutan has %d banana.\n'

    def setUp(self):
        super().setUp()
        self.project.access_control = Project.ACCESS_PRIVATE
        self.project.translation_review = True
        self.project.save()
        self.translator = self.make_user('translator', 'Translate')
        self.reviewer = self.make_user('reviewer', 'Review')
        self.outsider = self.make_user('outsider', None)
        cache.clear()

    def make_user(self, name, team, **extra):
        user = User.objects.create_user(name, f'{name}@example.com', 'x', full_name=name.title(), **extra)
        if team:
            self.project.add_user(user, team, allow_bot=extra.get('is_bot', False))
        return User.objects.get(pk=user.pk)  # fresh permission cache

    # ---- fresh objects (cached properties such as enable_review are recomputed) ----
    def tr(self, language='cs'):
        return Translation.objects.get(component=self.component, language__code=language)

    def unit(self, source=HELLO, language='cs'):
        return Unit.objects.get(translation__component=self.component, translation__language__code=language,
                                source__startswith=source)

    def set_unit(self, unit, target, state):
        """Put a unit into a start state directly in the database (test arrangement, no business logic)."""
        Unit.objects.filter(pk=unit.pk).update(target=target, state=state, original_state=state)
        return Unit.objects.get(pk=unit.pk)

    def workflow(self, language='cs', **fields):
        WorkflowSetting.objects.update_or_create(project=self.project, language=self.tr(language).language,
                                                 defaults=fields)

    def set_project(self, **fields):
        Project.objects.filter(pk=self.project.pk).update(**fields)
        self.project = Project.objects.get(pk=self.project.pk)
        cache.clear()

    def set_component(self, **fields):
        type(self.component).objects.filter(pk=self.component.pk).update(**fields)
        self.component = type(self.component).objects.get(pk=self.component.pk)
        cache.clear()

    def perm(self, user, permission, obj, **kwargs):
        return User.objects.get(pk=user.pk).has_perm(permission, obj, **kwargs) if kwargs else \
            User.objects.get(pk=user.pk).has_perm(permission, obj)
