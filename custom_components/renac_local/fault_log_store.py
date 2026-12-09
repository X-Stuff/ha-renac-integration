"""The entry's fault log (the core's fault_log.py) in Home Assistant's storage: one JSON file per entry,
`.storage/renac_local.faults.<entry id>`. Loaded at the entry's setup, saved a few seconds after each change and at
the unload, so the next setup loads it; deleted with the entry. A file that does not hold a log is logged and
replaced by an empty log."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .renac_protocol.fault_log import FaultLog

LOGGER = logging.getLogger(__name__)

# How long after a change the log is saved: the changes of a few reads in one write.
SAVE_DELAY_S = 10.0


def fault_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store[dict[str, Any]](hass, 1, f"{DOMAIN}.faults.{entry_id}")


class FaultLogStore:
    """The entry's fault log and its file."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self.log = FaultLog()
        self._store = fault_store(hass, entry_id)
        self._unsaved = False

    async def load(self) -> None:
        data = await self._store.async_load()
        if data is None:
            return
        try:
            self.log = FaultLog.from_dict(data)
        except (KeyError, TypeError, ValueError) as error:
            LOGGER.warning("%s does not hold a fault log (%r); starting an empty one", self._store.path, error)

    @callback
    def update(self, faults: list[str]) -> None:
        """The faults on now, into the log; a change is saved a little later."""
        if self.log.update(faults, dt_util.utcnow()):
            self._unsaved = True
            self._store.async_delay_save(self._data, SAVE_DELAY_S)

    async def save(self) -> None:
        """Saves now what is not saved yet."""
        if self._unsaved:
            await self._store.async_save(self._data())

    def _data(self) -> dict[str, Any]:
        self._unsaved = False
        return self.log.to_dict()


async def remove_fault_log(hass: HomeAssistant, entry_id: str) -> None:
    """The entry's fault log file deleted."""
    await fault_store(hass, entry_id).async_remove()
