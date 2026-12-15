"""Reading one poll group through a connection: its ranges in order, each a fn 3 read, and where it failed.

A range the inverter refuses (an exception reply) is recorded and the group goes on: the link is fine. A range not
answered, after the connection's own retries, is sent once more after TIMEOUT_BACKOFF_S: the cloud can keep the module
busy for a while; not answered again, or the connection lost, it ends the group. The blocks read stay in the result
either way. The result carries words only; the inverter (inverter.py) stores them and decodes on demand.
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field

from .channel import ChannelError
from .connection import Connection, ReplyTimeout
from .const import TIMEOUT_BACKOFF_S
from .frames import EXCEPTION_NAMES, ModbusFrame
from .groups import PollGroup, RegisterRange
from .registers import Block

LOGGER = logging.getLogger(__name__)


@dataclass
class GroupResult:
    """What one read of a group gave: its blocks, where it failed, the ranges that did each with why, and when."""

    group: PollGroup
    blocks: list[Block] = field(default_factory=list)
    error: str | None = None
    duration_s: float = 0.0
    # Monotonic seconds, for the schedule.
    finished_at: float = 0.0

    @property
    def ok(self) -> bool:
        return self.error is None


async def read_group(connection: Connection, group: PollGroup) -> GroupResult:
    """Reads the group's ranges through the connection."""
    # perf_counter for the duration, as the connection's round trips; finished_at stays monotonic for the schedule.
    started = time.perf_counter()
    result = GroupResult(group)
    errors = []
    for block_range in group.ranges:
        where = f"{block_range.address} x{block_range.count}"
        try:
            reply = await read_range(connection, block_range)
        except (ReplyTimeout, ChannelError) as error:
            errors.append(f"{where}: {error}")
            break
        if reply.is_exception:
            code = reply.exception_code or 0
            errors.append(f"{where}: exception {code:02d} ({EXCEPTION_NAMES.get(code, 'unknown')})")
            continue
        result.blocks.append(Block(block_range.address, reply.registers()))
    result.error = "; ".join(errors) or None
    result.duration_s = time.perf_counter() - started
    result.finished_at = time.monotonic()
    return result


async def read_range(connection: Connection, block_range: RegisterRange) -> ModbusFrame:
    """One range's read; not answered, it is sent once more after TIMEOUT_BACKOFF_S. Raises ReplyTimeout when that one
    is not answered either, ChannelError when the connection is lost."""
    try:
        return await connection.read(block_range.address, block_range.count)
    except ReplyTimeout as error:
        LOGGER.debug("%s x%s: %s; once more in %g s", block_range.address, block_range.count, error, TIMEOUT_BACKOFF_S)
    await asyncio.sleep(TIMEOUT_BACKOFF_S)
    return await connection.read(block_range.address, block_range.count)
