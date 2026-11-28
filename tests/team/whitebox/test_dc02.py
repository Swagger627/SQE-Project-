"""DC-02 (test-basis.md §4): a read-only string whose text is filled while read-only does not return to its earlier
state when the read-only flag is removed.

1. A translated unit (state 20) becomes read-only through the `read-only` flag: Unit.update_state stores
   original_state = 20 and state = 100 (S/trans/models/unit.py L2147-2154).
2. The text is changed while it is read-only, as the "Fill read-only strings" add-on does: Unit.translate(...,
   STATE_READONLY) skips `original_state = state` on purpose (L3380-3383), but save_backend sets
   original_state = state = 100 (L2644).
3. The flag is removed: update_state restores state = original_state (L2155-2157), which is now 100.

The first test documents the observed behaviour; the second asserts the intended behaviour as a strict expected
failure, so a fix shows up as an unexpected pass.
"""

import pytest

from weblate.utils.state import STATE_READONLY, STATE_TRANSLATED

from sqe_base import SQETestCase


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

    def test_observed_behaviour_string_stays_read_only(self):
        unit = self.scenario()
        assert (unit.state, unit.original_state) == (STATE_READONLY, STATE_READONLY)

    @pytest.mark.xfail(strict=True, reason='DC-02: original_state overwritten by save_backend (L2644) for read-only saves')
    def test_intended_behaviour_string_returns_to_translated(self):
        assert self.scenario().state == STATE_TRANSLATED
