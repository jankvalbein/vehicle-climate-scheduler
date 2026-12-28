"""Read existing HA observations without contacting external services."""
from dataclasses import dataclass
from datetime import timedelta
from .ambient import as_celsius

@dataclass(frozen=True)
class AmbientObservation:
    temperature_celsius: float | None
    reason: str

    @property
    def valid(self):
        return self.temperature_celsius is not None

def read_ambient(hass, entity_id, now, max_age_minutes=90):
    """Read a weather entity or temperature sensor; reject unusable reports.

    HA last_reported is a local reporting timestamp, not a guarantee of
    the original provider's measurement time or geographical relevance.
    Location compatibility must be established separately.
    """
    if not isinstance(entity_id, str) or entity_id.split(".")[0] not in ("weather", "sensor"):
        return AmbientObservation(None, "ambient_invalid_source")
    state = hass.states.get(entity_id)
    if state is None or state.state in ("unknown", "unavailable"):
        return AmbientObservation(None, "ambient_unavailable")
    reported = getattr(state, "last_reported", None)
    if reported is None or reported > now or now-reported > timedelta(minutes=max_age_minutes):
        return AmbientObservation(None, "ambient_stale")
    if entity_id.startswith("weather."):
        value = state.attributes.get("temperature")
        unit = state.attributes.get("temperature_unit")
    else:
        if state.attributes.get("device_class") != "temperature":
            return AmbientObservation(None, "ambient_invalid_source")
        value = state.state
        unit = state.attributes.get("unit_of_measurement")
    temperature = as_celsius(value, unit)
    if temperature is None:
        return AmbientObservation(None, "ambient_invalid_temperature")
    return AmbientObservation(temperature, "ambient_observed")
