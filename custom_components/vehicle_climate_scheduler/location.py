"""Vehicle location discovery without manufacturer API calls."""
from dataclasses import dataclass
from datetime import timedelta
from math import isfinite
from homeassistant.helpers import entity_registry as er

@dataclass(frozen=True)
class VehicleLocation:
    latitude: float | None = None
    longitude: float | None = None
    reason: str = "location_unavailable"

    @property
    def valid(self):
        return self.latitude is not None and self.longitude is not None

def vehicle_tracker(hass, binding):
    """Only accept a unique enabled tracker on the exact bound vehicle."""
    registry = er.async_get(hass)
    climate = registry.async_get(binding.get("entity_id", ""))
    if (not climate or not climate.device_id or climate.disabled_by
            or not climate.config_entry_id
            or climate.device_id != binding.get("device_id")
            or climate.platform != binding.get("provider")):
        return None
    candidates = [entry.entity_id for entry in er.async_entries_for_device(
        registry, climate.device_id, include_disabled_entities=False)
        if entry.domain == "device_tracker"
        and entry.platform == climate.platform
        and entry.config_entry_id == climate.config_entry_id]
    return candidates[0] if len(candidates) == 1 else None

def read_location(hass, binding, now, max_age_minutes=30):
    """A reported GPS position is not proof of stationary or safe parking."""
    entity_id = vehicle_tracker(hass, binding)
    if not entity_id:
        return VehicleLocation(reason="location_tracker_unresolved")
    state = hass.states.get(entity_id)
    if state is None or state.state in ("unknown", "unavailable"):
        return VehicleLocation()
    reported = getattr(state, "last_reported", None)
    if reported is None or reported > now or now-reported > timedelta(minutes=max_age_minutes):
        return VehicleLocation(reason="location_stale")
    if state.attributes.get("source_type") != "gps":
        return VehicleLocation(reason="location_not_gps")
    try:
        lat, lon = (state.attributes.get(key) for key in ("latitude", "longitude"))
        if isinstance(lat, bool) or isinstance(lon, bool):
            raise ValueError
        lat, lon = float(lat), float(lon)
        if not isfinite(lat) or not isfinite(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise ValueError
    except (TypeError, ValueError, OverflowError):
        return VehicleLocation(reason="location_invalid_coordinates")
    return VehicleLocation(lat, lon, "location_reported")
