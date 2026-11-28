"""API unit update, white-box: F02 UnitViewSet._perform_unit_update (BR-02, BR-03, BR-04), via PATCH /api/units/{id}/.

Requests go through DRF's test client with real authentication, serializer and view. Two branches cannot be reached
through HTTP because the serializer rejects the input first (see OBS-01); they are exercised by calling the real
view method with a serializer holding the validated data, which is what DRF passes to it.
"""

from types import SimpleNamespace
from unittest import mock

from django.http import Http404
from django.urls import reverse
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIClient

from weblate.api.views import UnitViewSet
from weblate.trans.models import Unit
from weblate.utils.state import STATE_APPROVED, STATE_EMPTY, STATE_TRANSLATED

from sqe_base import SQETestCase


def errors(response):
    body = response.json()
    if isinstance(body, dict) and 'errors' in body:
        return ' | '.join(f"{e.get('attr')}: {e.get('detail')}" for e in body['errors'])
    return str(body)


class F02ApiUnitUpdate(SQETestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.make_user('admin1', 'Administration')

    def patch(self, user, unit, body):
        client = APIClient()
        client.force_authenticate(user)
        return client.patch(reverse('api:unit-detail', kwargs={'pk': unit.pk}), body, format='json')

    def stored(self, unit):
        u = Unit.objects.get(pk=unit.pk)
        return u.target, u.state

    def test_translate_and_approve(self):
        unit = self.unit()
        r = self.patch(self.translator, unit, {'target': ['Ahoj\n'], 'state': STATE_TRANSLATED})
        assert r.status_code == 200 and self.stored(unit) == ('Ahoj\n', STATE_TRANSLATED)
        r = self.patch(self.reviewer, unit, {'target': ['Ahoj\n'], 'state': STATE_APPROVED})
        assert r.status_code == 200 and self.stored(unit) == ('Ahoj\n', STATE_APPROVED)

    def test_rule_rejections_leave_unit_unchanged(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        cases = [
            ({'target': ['Ahoj\n']}, 400, 'Please provide both state and target for a partial update'),
            # target missing: the plural check (L4866) turns [] into [''] and refuses first, so `not new_target`
            # at L4871 can never be true (OBS-12); the request is still refused with 400
            ({'state': STATE_TRANSLATED}, 400, 'Number of plurals does not match'),
            ({'target': ['Ahoj\n'], 'state': 11}, 400, 'This state cannot be set manually.'),
            ({'target': ['Ahoj\n'], 'state': 12}, 400, 'This state cannot be set manually.'),
            ({'target': ['Ahoj\n'], 'state': 100}, 400, 'Invalid state'),
            ({'target': ['Ahoj\n'], 'state': STATE_EMPTY}, 400, 'Can not use empty state with non empty target'),
            ({'target': ['Ahoj\n', 'navíc'], 'state': STATE_TRANSLATED}, 400, 'Number of plurals does not match'),
            ({'target': ['Ahoj\n'], 'state': STATE_APPROVED}, 400, 'You do not have permission to approve translations.'),
        ]
        for body, status, message in cases:
            with self.subTest(body=body):
                r = self.patch(self.translator, unit, body)
                assert (r.status_code, message in errors(r)) == (status, True), errors(r)
                assert self.stored(unit) == ('Ahoj\n', STATE_TRANSLATED)

    def test_approved_unit_protected_from_translator(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_APPROVED)
        r = self.patch(self.translator, unit, {'target': ['Změna\n'], 'state': STATE_TRANSLATED})
        assert r.status_code == 403 and 'Only reviewers can change approved strings' in errors(r)
        assert self.stored(unit) == ('Ahoj\n', STATE_APPROVED)

    def test_read_only_unit(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', 100)
        r = self.patch(self.reviewer, unit, {'target': ['Změna\n'], 'state': STATE_TRANSLATED})
        assert r.status_code == 403 and 'The string is read-only.' in errors(r)

    def test_source_properties_only_on_source_strings(self):
        r = self.patch(self.admin, self.unit(), {'explanation': 'x'})
        assert r.status_code == 403 and 'Source strings properties can be set only on source strings' in errors(r)
        r = self.patch(self.translator, self.unit(language='en'), {'explanation': 'x'})
        assert r.status_code == 403  # source string, but no source.edit permission

    def test_source_explanation_and_labels(self):
        source = self.unit(language='en')
        r = self.patch(self.admin, source, {'explanation': 'Greeting on the home page'})
        assert r.status_code == 200 and Unit.objects.get(pk=source.pk).explanation == 'Greeting on the home page'
        r = self.patch(self.admin, source, {'labels': []})  # labels without explanation: explanation untouched
        assert r.status_code == 200 and Unit.objects.get(pk=source.pk).explanation == 'Greeting on the home page'

    def test_extra_flags_permission_and_effect(self):
        unit = self.unit()
        r = self.patch(self.translator, unit, {'extra_flags': 'max-length:5'})
        assert r.status_code == 403 and 'You do not have permission to edit string flags.' in errors(r)
        r = self.patch(self.admin, unit, {'extra_flags': 'max-length:5'})
        assert r.status_code == 200 and Unit.objects.get(pk=unit.pk).get_max_length() == 5

    def test_extra_flags_with_translation(self):
        unit = self.unit()
        r = self.patch(self.admin, unit, {'extra_flags': 'max-length:30', 'target': ['Ahoj\n'], 'state': STATE_TRANSLATED})
        assert r.status_code == 200 and self.stored(unit) == ('Ahoj\n', STATE_TRANSLATED)

    def test_limit_lowered_by_submitted_flags(self):
        unit = self.unit()  # N = 140 from the source length, H = 2400 during serializer validation
        r = self.patch(self.admin, unit, {'extra_flags': 'max-length:5', 'target': ['x' * 1100 + '\n'], 'state': STATE_TRANSLATED})
        # the submitted flag lowers N to 5, so H = 1050 when Unit.translate validates the text
        assert r.status_code == 400 and 'Translation text too long!' in errors(r)
        assert self.stored(unit) == ('', STATE_EMPTY)

    def test_unit_removed_during_update(self):
        with mock.patch.object(Unit, 'translate', side_effect=Unit.DoesNotExist):
            r = self.patch(self.translator, self.unit(), {'target': ['Ahoj\n'], 'state': STATE_TRANSLATED})
        assert r.status_code == 404

    def view_call(self, unit, data, user=None):
        view = UnitViewSet()
        view.request = SimpleNamespace(user=user or self.translator)
        view.permission_denied = mock.Mock(side_effect=AssertionError('denied'))
        view._perform_unit_update(SimpleNamespace(validated_data=data, instance=unit))

    def test_non_empty_state_with_empty_target_branch(self):
        # Unreachable via HTTP: the serializer refuses blank text unless state is 0 (F03). OBS-01.
        unit = self.unit()
        with self.assertRaises(ValidationError) as err:
            self.view_call(unit, {'target': [''], 'state': STATE_TRANSLATED})
        assert 'Can not use non empty state with empty target' in str(err.exception.detail)

    def test_edit_denied_branch_reports_reason(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_APPROVED)
        with self.assertRaisesMessage(AssertionError, 'denied'):
            self.view_call(unit, {'target': ['Změna\n'], 'state': STATE_TRANSLATED})

    def test_no_translation_fields(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        self.view_call(unit, {})  # nothing to do: no translate, no source properties
        assert self.stored(unit) == ('Ahoj\n', STATE_TRANSLATED)


_ = Http404  # imported for readers: Unit.DoesNotExist is mapped to Http404 (404) by the view
