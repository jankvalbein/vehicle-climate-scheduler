"""Read-only, per-profile automation entities."""
from datetime import datetime, timedelta
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util
from .const import DOMAIN, profile_ready_signal
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from .dispatch import climate_session_marker

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ProfileSensor(entry), ProfileTimestamp(entry, "next_departure", "Next departure"),
                        ProfileTimestamp(entry, "next_climate_start", "Next climate start"),
                        ProfileValue(entry, "operating_mode", "Operating mode"),
                        ProfileValue(entry, "session_status", "Climate session status")])

class ProfileEntity(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, entry, key, name):
        self._entry = entry
        self._key = key
        self._attr_translation_key = key
        self._attr_suggested_object_id = f"{entry.title} {name}"
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.title, "manufacturer": "Vehicle Climate Scheduler",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, profile_ready_signal(self._entry.entry_id), self.async_write_ha_state))
        self.async_on_remove(async_track_time_interval(self.hass, self._refresh, timedelta(seconds=15)))

    async def _refresh(self, _now):
        self.async_write_ha_state()

    @property
    def calendar(self):
        return self._entry.runtime_data.get("calendar")

    @property
    def available(self):
        return bool(self.calendar and self.calendar._active)

    @property
    def extra_state_attributes(self):
        return {"vehicle_id": self._entry.entry_id}

class ProfileSensor(ProfileEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["setup_only", "simulation", "preview", "live"]

    def __init__(self, entry):
        super().__init__(entry, "status", "Scheduler status")

    @property
    def native_value(self):
        cal = self.calendar
        if not cal:
            return "setup_only"
        if cal._live_configured() and cal._live_armed_at:
            return "live"
        if cal._script_armed_at:
            return "preview"
        if cal._armed_at:
            return "simulation"
        return "setup_only"

    @property
    def extra_state_attributes(self):
        cal = self.calendar
        return {**super().extra_state_attributes, "dispatch_enabled": self.native_value == "live",
                "safety_inhibited": cal.safety.inhibited if cal else True,
                "start_permitted": bool(cal and cal._start_permitted())}

class ProfileTimestamp(ProfileEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self):
        cal = self.calendar
        if not cal:
            return None
        now = dt_util.utcnow()
        events = cal._calendar_events(now, now + timedelta(days=366))
        future = [event for event in events if event.start > now]
        if self._key == "next_departure":
            return future[0].start if future else None
        settings = {event["uid"]: event for event in cal._events}
        starts = [event.start - timedelta(minutes=settings[event.uid].get("minutes", 30))
                  for event in future]
        return min((start for start in starts if start > now), default=None)

class ProfileValue(ProfileEntity):
    _attr_device_class = SensorDeviceClass.ENUM

    def __init__(self, entry, key, name):
        super().__init__(entry, key, name)
        self._attr_options = (["off", "simulation", "preview", "live"] if key == "operating_mode"
                              else ["idle", "start_pending", "reported_active", "stop_pending", "uncertain"])

    @property
    def native_value(self):
        cal = self.calendar
        if not cal:
            return None
        if self._key == "operating_mode":
            return self._entry.options.get("mode", "off")
        if cal._live_session is not None:
            row = cal._live_session
            binding = row.get("climate_binding", {})
            state = self.hass.states.get(binding["entity_id"]) if binding.get("entity_id") else None
            marker = climate_session_marker(state, row["temperature"], binding, self.hass)
            return "reported_active" if (cal._stop_permitted(row) and marker and marker == row.get("session_marker")) else "uncertain"
        rows = [row for row in cal._journal.values() if row.get("live_run")]
        if not rows:
            return "idle"
        latest = max(rows, key=lambda row: row["recorded_at"])
        status = latest.get("status")
        if status in ("dispatch_pending", "live_start_pending"):
            return "start_pending"
        if status == "live_stop_pending":
            return "stop_pending"
        if status in ("live_running", "live_recovery_manual", "live_released",
                      "dispatch_uncertain", "live_stop_uncertain", "climate_returned",
                      "climate_reported_active"):
            return "uncertain"
        return "idle"
