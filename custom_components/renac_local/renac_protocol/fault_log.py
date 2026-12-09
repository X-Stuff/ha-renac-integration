"""The fault log: each fault the inverter raised and when, for reports over a day, a week or a month.

At every read of the fault words, each fault not among the active ones is an entry at the time of the read: a fault
that stays on is counted once, one that clears and comes back is counted again. The active faults are kept with the
entries, so a log restored after a restart does not count again a fault that was on before it. Entries older than KEEP
go, and the oldest go while there are more than MAX_ENTRIES: a fault that keeps coming and going does not fill the
disk. The times are aware datetimes, kept as given; Home Assistant keeps the log in its storage.
"""

from __future__ import annotations

import bisect
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

# How long an entry is kept: a year.
KEEP = timedelta(days=366)
# The most entries kept.
MAX_ENTRIES = 10_000


@dataclass(frozen=True)
class FaultEntry:
    """One fault raised: when, and its name as the Faults sensor shows it."""

    time: datetime
    fault: str


class FaultLog:
    """The faults raised, oldest first, and the faults on at the last read."""

    def __init__(self, active: Iterable[str] = (), entries: Iterable[FaultEntry] = ()) -> None:
        self.active = frozenset(active)
        self.entries = sorted(entries, key=lambda entry: entry.time)

    def update(self, faults: Iterable[str], now: datetime) -> bool:
        """The faults on now, read from the fault words: each one not on before is an entry at `now`. True when the
        log changed: a fault raised or cleared."""
        on = list(dict.fromkeys(faults))
        if frozenset(on) == self.active:
            return False
        self.entries += [FaultEntry(now, fault) for fault in on if fault not in self.active]
        self.active = frozenset(on)
        self._drop_old(now)
        return True

    def between(self, start: datetime | None = None, end: datetime | None = None) -> list[FaultEntry]:
        """The entries from `start` up to `end`, `end` not included; a limit left out is no limit."""
        return [entry for entry in self.entries if (start is None or entry.time >= start) and (end is None or entry.time < end)]

    def _drop_old(self, now: datetime) -> None:
        """The entries older than KEEP, and the oldest beyond MAX_ENTRIES, dropped."""
        old = bisect.bisect_left(self.entries, now - KEEP, key=lambda entry: entry.time)
        del self.entries[: max(old, len(self.entries) - MAX_ENTRIES)]

    def to_dict(self) -> dict[str, Any]:
        """The log as JSON takes it: the active faults, and the entries with their times in ISO 8601."""
        return {"active": sorted(self.active), "faults": [{"time": entry.time.isoformat(), "fault": entry.fault} for entry in self.entries]}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> FaultLog:
        """The log `to_dict` made. Raises KeyError, TypeError or ValueError when the data is not one."""
        entries = [FaultEntry(datetime.fromisoformat(item["time"]), str(item["fault"])) for item in data["faults"]]
        return cls((str(fault) for fault in data["active"]), entries)
