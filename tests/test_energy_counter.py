"""The energy counter: the positive power of the reading before, times the time since, within the gap limit."""

from __future__ import annotations

import pytest

from renac_protocol.energy_counter import EnergyCounter


def test_the_counter_sums_the_positive_power_before_each_reading_within_the_gap_limit() -> None:
    counter = EnergyCounter(1.0)
    counter.add(1800, 0, max_gap_s=60)
    # 1800 W for 30 s: 0.015 kWh; the same reading again adds nothing.
    counter.add(-500, 30, max_gap_s=60)
    counter.add(-500, 30, max_gap_s=60)
    # The power before is not positive: nothing.
    counter.add(3600, 60, max_gap_s=60)
    # 100 s, over the limit: nothing; then 3600 W for 30 s: 0.03 kWh.
    counter.add(3600, 160, max_gap_s=60)
    counter.add(0, 190, max_gap_s=60)
    # Nothing across stop().
    counter.add(1000, 200, max_gap_s=60)
    counter.stop()
    counter.add(1000, 210, max_gap_s=60)
    assert counter.kwh == pytest.approx(1.045)
