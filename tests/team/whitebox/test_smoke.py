"""Smoke test: Weblate's own fixture loads and Unit.translate stores a translation in the throwaway test database."""

from weblate.trans.models import Unit
from weblate.trans.tests.test_views import FixtureTestCase
from weblate.utils.state import STATE_TRANSLATED


class SmokeTest(FixtureTestCase):
    def test_translate_saves_unit(self):
        unit = self.get_unit()
        self.assertTrue(unit.translate(self.user, 'Ahoj světe!\n', STATE_TRANSLATED))
        stored = Unit.objects.get(pk=unit.pk)
        self.assertEqual((stored.target, stored.state), ('Ahoj světe!\n', STATE_TRANSLATED))
