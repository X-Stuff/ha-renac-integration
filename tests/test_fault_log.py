"""The fault log: a fault counted once while it stays on and again after it clears, the entries of a time range, the
log restored, the old entries and those beyond the limit dropped."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from renac_protocol.fault_log import KEEP, MAX_ENTRIES, FaultEntry, FaultLog

START = datetime(2026, 12, 1, tzinfo=UTC)


def at(minutes: int) -> datetime:
    return START + timedelta(minutes=minutes)


def test_a_fault_counts_once_while_on_and_again_after_it_clears_also_in_a_restored_log() -> None:
    log = FaultLog()
    assert log.update(["MainsLost"], at(0))
    assert not log.update(["MainsLost"], at(1))
    assert log.update(["MainsLost", "GridVoltFault"], at(2))
    # Cleared: no entry, but a change to keep.
    assert log.update([], at(3))
    assert log.update(["MainsLost"], at(4))
    assert log.entries == [FaultEntry(at(0), "MainsLost"), FaultEntry(at(2), "GridVoltFault"), FaultEntry(at(4), "MainsLost")]
    assert log.between(at(1), at(4)) == [FaultEntry(at(2), "GridVoltFault")]

    restored = FaultLog.from_dict(log.to_dict())
    assert (restored.active, restored.entries) == (frozenset({"MainsLost"}), log.entries)
    assert not restored.update(["MainsLost"], at(5))


def test_the_entries_older_than_kept_and_the_oldest_beyond_the_limit_go() -> None:
    log = FaultLog()
    log.update(["MainsLost"], START)
    log.update([], START)
    log.update(["MainsLost"], START + KEEP + timedelta(seconds=1))
    assert log.entries == [FaultEntry(START + KEEP + timedelta(seconds=1), "MainsLost")]

    log = FaultLog()
    for minute in range(MAX_ENTRIES + 1):
        log.update([f"fault {minute}"], at(minute))
    assert len(log.entries) == MAX_ENTRIES
    assert log.entries[0] == FaultEntry(at(1), "fault 1")
