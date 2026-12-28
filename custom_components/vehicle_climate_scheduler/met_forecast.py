"""Pure MET Locationforecast data handling. No network requests."""
from datetime import datetime, timedelta
from math import isfinite
from .ambient import as_celsius
from .ambient_source import AmbientObservation

def location_key(latitude, longitude):
    """Coarsen coordinates to 2 decimals before any future external lookup."""
    if isinstance(latitude, bool) or isinstance(longitude, bool):
        raise ValueError("Invalid coordinates")
    if not all(isfinite(v) for v in (latitude, longitude)):
        raise ValueError("Invalid coordinates")
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("Invalid coordinates")
    return (round(latitude, 2), round(longitude, 2))

def forecast_temperature(payload, now):
    """Select the closest model timestep within 60 minutes of the decision.

    The result is forecast air temperature, not a measured observation.
    """
    try:
        properties = payload["properties"]
        meta = properties["meta"]
        if meta["units"]["air_temperature"] != "celsius":
            raise ValueError("Unexpected forecast unit")
        updated = datetime.fromisoformat(meta["updated_at"])
        if updated > now or now-updated > timedelta(hours=12):
            return AmbientObservation(None, "forecast_stale")
        candidates = []
        for step in properties["timeseries"]:
            timestamp = datetime.fromisoformat(step["time"])
            distance = abs(timestamp-now)
            if distance <= timedelta(minutes=60):
                value = as_celsius(step["data"]["instant"]["details"]["air_temperature"], "°C")
                if value is not None:
                    candidates.append((distance, timestamp, value))
        if candidates:
            return AmbientObservation(min(candidates)[2], "forecast_estimate")
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError):
        pass
    return AmbientObservation(None, "forecast_unavailable")
