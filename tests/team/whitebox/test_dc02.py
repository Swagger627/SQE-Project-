"""DC-02 (test-basis.md §4, GitHub issue in docs/ci-defects-quality-gates.md): a read-only string whose text is filled
while read-only does not return to its earlier state when the read-only flag is removed.

1. A translated unit (state 20) becomes read-only through the `read-only` flag: Unit.update_state stores
   original_state = 20 and state = 100 (S/trans/models/unit.py L2147-2154).
2. The text is changed while it is read-only, as the "Fill read-only strings" add-on does: Unit.translate(...,
   STATE_READONLY) skips `original_state = state` on purpose (L3380-3383), but save_backend sets
   original_state = state = 100 (L2644).
3. The flag is removed: update_state restores state = original_state (L2155-2157), which is now 100.

Which behaviour is expected depends on the application under test (sqe_base.APPLICATION):
- `pinned` (default; upstream/weblate exactly as released): the defect is present. The observed behaviour is asserted
  and the intended behaviour is a strict expected failure, so an unexpected fix shows up.
- `patched` (pinned Weblate plus patches/weblate/*.patch, CI job "Patched application"): the team decided to fix
  DC-02, so the intended behaviour is a plain regression test that must pass.
"""

from unittest import mock

import pytest
from django.test.utils import override_settings

from weblate.addons.generate import FillReadOnlyAddon
from weblate.utils.state import STATE_READONLY, STATE_TRANSLATED

from sqe_base import DC02_FIXED, SQETestCase

PINNED_ONLY = pytest.mark.skipif(DC02_FIXED, reason='documents the defect of the pinned release; the patched application fixes DC-02')
FIXED_ONLY = pytest.mark.xfail(not DC02_FIXED, strict=True, reason='DC-02: original_state overwritten by save_backend (L2644) for read-only saves')


class DC02ReadOnlyOriginalState(SQETestCase):
    def scenario(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        self.set_component(check_flags='read-only')
        unit = self.unit()
        unit.update_state()
        stored = self.unit()
        assert (stored.state, stored.original_state) == (STATE_READONLY, STATE_TRANSLATED)  # step 1 works
        stored.translate(self.reviewer, 'Ahoj světe\n', STATE_READONLY)  # step 2 (as the add-on does)
        self.set_component(check_flags='')
        unit = self.unit()
        unit.update_state()  # step 3
        return self.unit()

    @PINNED_ONLY
    def test_observed_behaviour_string_stays_read_only(self):
        unit = self.scenario()
        assert (unit.state, unit.original_state) == (STATE_READONLY, STATE_READONLY)

    @FIXED_ONLY
    def test_intended_behaviour_string_returns_to_translated(self):
        unit = self.scenario()
        assert (unit.state, unit.original_state) == (STATE_TRANSLATED, STATE_TRANSLATED)
        assert unit.target == 'Ahoj světe\n'  # the text written while read-only is kept


class DC02FillReadOnlyAddon(SQETestCase):
    """The same defect through the product path that triggers it: the real "Fill read-only strings" add-on."""

    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def scenario(self):
        unit = self.set_unit(self.unit(), 'Ahoj\n', STATE_TRANSLATED)
        with self.captureOnCommitCallbacks(execute=True):  # installed only; it runs below, after the flag is set
            addon = FillReadOnlyAddon.create(acting_user=self.reviewer, component=self.component, run=False)
        self.set_component(check_flags='read-only')
        self.unit().update_state()
        assert (self.unit().state, self.unit().original_state) == (STATE_READONLY, STATE_TRANSLATED)
        # the white-box fixture has no Git repository: only the add-on's final file commit is replaced by a stub
        with self.captureOnCommitCallbacks(execute=True), mock.patch.object(type(self.component), 'commit_pending') as commit:
            addon.daily_component(self.component)  # fills the read-only string with its source text
        commit.assert_called_once()
        filled = self.unit()
        assert (filled.target, filled.state) == (filled.source, STATE_READONLY)
        self.set_component(check_flags='')
        self.unit().update_state()  # the string is editable again
        return self.unit()

    @PINNED_ONLY
    def test_observed_behaviour_filled_string_stays_read_only(self):
        assert self.scenario().state == STATE_READONLY

    @FIXED_ONLY
    def test_intended_behaviour_filled_string_returns_to_translated(self):
        unit = self.scenario()
        assert (unit.state, unit.original_state) == (STATE_TRANSLATED, STATE_TRANSLATED)
