"""Evidence for the four equivalent mutants (docs/white-box-testing.md section 7): each test checks the fact about the
input domain that makes the mutant unable to change behaviour. They pass on the original source and on the mutants.

S10  F19 L673  `project and not check_enforced_2fa(...)` -> `not check_enforced_2fa(...)`
     `project` is always a saved Project: every accepted object type reaches it through a non-nullable foreign key,
     other types raise TypeError before L673, and Project defines no __bool__/__len__, so it is always truthy.
S14  F19 L756  dropping `translation.suggestion_voting` from the auto-accept condition
     Weblate refuses auto-accept without voting on every input path (Component.clean, WorkflowSetting.clean, used by
     the forms and by the API serializers), and a translation takes both values from the same source.
S17  F19 L757  `suggestion_autoaccept > 0` -> `!= 0`
     Both fields are PositiveSmallIntegerField: the database refuses negative values, so `> 0` equals `!= 0`.
S03  F15 L109  `new_target == old_target` -> `is`: no data fact is needed; the argument is a line-by-line reading of
     F15 for equal lists (white-box-testing.md section 7), since the original returns before the rest runs.
"""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from weblate.trans.models import Category, Component, Project
from weblate.trans.models.workflow import WorkflowSetting

from sqe_base import SQETestCase


class EquivalentMutantDomains(SQETestCase):
    def test_s10_project_is_never_none(self):
        assert Component._meta.get_field('project').null is False
        assert Category._meta.get_field('project').null is False
        assert '__bool__' not in vars(Project) and '__len__' not in vars(Project)

    def test_s14_auto_accept_requires_voting_on_every_input_path(self):
        component = Component.objects.get(pk=self.component.pk)
        component.suggestion_voting, component.suggestion_autoaccept = False, 2
        with self.assertRaises(ValidationError) as err:
            component.clean()
        assert 'only works with voting turned on' in str(err.exception)
        setting = WorkflowSetting(project=self.project, language=self.tr().language, suggestion_voting=False,
                                  suggestion_autoaccept=2)
        with self.assertRaises(ValidationError):
            setting.clean()

    def test_s17_negative_auto_accept_cannot_be_stored(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Component.objects.filter(pk=self.component.pk).update(suggestion_autoaccept=-1)
