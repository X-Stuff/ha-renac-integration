"""The integration's action `renac_local.get_faults`: the fault log of each inverter (fault_log_store.py) as its
response, keyed by the inverter's device id: the device's name, the faults on at the last read, and the faults raised
from `start` up to `end`, oldest first, each with its time in Home Assistant's time zone. Without `device_id`, every
inverter that is set up; without `start` or `end`, no limit on that side. It reads only."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .inverter_device import InverterDevice
from .renac_protocol.fault_log import FaultLog

GET_FAULTS = "get_faults"
ATTR_DEVICE_ID = "device_id"
ATTR_START = "start"
ATTR_END = "end"
GET_FAULTS_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_DEVICE_ID): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional(ATTR_START): cv.datetime,
        vol.Optional(ATTR_END): cv.datetime,
    }
)


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    @callback
    def get_faults(call: ServiceCall) -> ServiceResponse:
        return faults_response(hass, call)

    hass.services.async_register(DOMAIN, GET_FAULTS, get_faults, schema=GET_FAULTS_SCHEMA, supports_response=SupportsResponse.ONLY)


def faults_response(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    """The asked inverters' fault logs. Raises ServiceValidationError for a device that is not an inverter set up."""
    # A time without a time zone is in Home Assistant's.
    start, end = (dt_util.as_utc(call.data[key]) if key in call.data else None for key in (ATTR_START, ATTR_END))
    registry = dr.async_get(hass)
    logs: dict[str, tuple[dr.DeviceEntry, FaultLog]] = {}
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        device = getattr(entry, "runtime_data", None)
        registered = registry.async_get_device_by_identifier((DOMAIN, entry.entry_id), entry.entry_id)
        if isinstance(device, InverterDevice) and registered is not None:
            logs[registered.id] = (registered, device.fault_log.log)
    asked = call.data.get(ATTR_DEVICE_ID, list(logs))
    unknown = [device_id for device_id in asked if device_id not in logs]
    if unknown:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_fault_log", translation_placeholders={"devices": ", ".join(unknown)})
    response: dict[str, Any] = {}
    for device_id in asked:
        registered, log = logs[device_id]
        faults = [{"time": dt_util.as_local(entry.time).isoformat(), "fault": entry.fault} for entry in log.between(start, end)]
        response[device_id] = {"name": registered.name_by_user or registered.name, "active": sorted(log.active), "faults": faults}
    return response
