"""Energy counted from power readings, as Home Assistant's Riemann sum helper counts it with its left method: at each
reading, the power of the reading before, when it is positive, times the time since."""

from __future__ import annotations

# Watt-seconds in a kWh.
WS_PER_KWH = 3_600_000


class EnergyCounter:
    """kWh from power readings in W: at each reading, the power of the one before, when positive, times the seconds
    since. A gap longer than the limit given with the reading is not counted, nor one across stop()."""

    def __init__(self, kwh: float = 0.0) -> None:
        self.kwh = kwh
        # The reading before: its power in W and when it was taken (monotonic seconds).
        self._last: tuple[float, float] | None = None

    def add(self, power_w: float, at_s: float, max_gap_s: float) -> None:
        """A reading of `power_w` taken at `at_s`; the time since the reading before counts when it is more than 0 and
        at most `max_gap_s`. The same reading added again adds nothing."""
        if self._last is not None:
            last_power_w, last_at_s = self._last
            gap_s = at_s - last_at_s
            if 0 < gap_s <= max_gap_s and last_power_w > 0:
                self.kwh += last_power_w * gap_s / WS_PER_KWH
        self._last = (power_w, at_s)

    def stop(self) -> None:
        """No reading now: the time until the next one is not counted."""
        self._last = None
