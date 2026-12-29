"""Native safety inhibit control with profile-bound persistent preference."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from .const import DOMAIN, profile_ready_signal
from homeassistant.helpers.dispatcher import async_dispatcher_connect

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SafetyInhibitSwitch(entry)])

class SafetyInhibitSwitch(SwitchEntity):
    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_translation_key = "safety_inhibit"
    _attr_icon = "mdi:shield-lock"

    def __init__(self, entry):
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_safety_inhibit"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.title, "manufacturer": "Vehicle Climate Scheduler",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, profile_ready_signal(self._entry.entry_id), self.async_write_ha_state))

    @property
    def calendar(self):
        runtime = getattr(self._entry, "runtime_data", None)
        return runtime.get("calendar") if isinstance(runtime, dict) else None

    @property
    def available(self):
        cal = self.calendar
        return bool(cal and cal._active and self._entry.options.get("native_safety") is True)

    @property
    def is_on(self):
        cal = self.calendar
        return True if cal is None else cal.safety.inhibited

    async def async_turn_on(self, **kwargs):
        cal = self.calendar
        if cal is None:
            raise HomeAssistantError("Vehicle profile unavailable")
        # Do not wait on the scheduler lock: a command may be in flight.
        try:
            await cal.set_safety_inhibited(True)
        finally:
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        cal = self.calendar
        if not self.available or cal is None or not cal._live_configured():
            raise HomeAssistantError("Native physical safety control is not configured")
        try:
            await cal.set_safety_inhibited(False)
        finally:
            self.async_write_ha_state()
