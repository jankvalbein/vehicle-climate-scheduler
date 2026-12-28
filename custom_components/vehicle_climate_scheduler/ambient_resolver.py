"""Temperature decisions using local sources or previously cached forecasts."""
from math import radians, sin, cos, asin, sqrt, isfinite
from .ambient_source import AmbientObservation, read_ambient
from .location import read_location

def distance_meters(lat_a, lon_a, lat_b, lon_b):
    a, b = radians(lat_a), radians(lat_b)
    value = sin((b-a)/2)**2 + cos(a)*cos(b)*sin(radians(lon_b-lon_a)/2)**2
    return 6371000 * 2 * asin(sqrt(max(0, min(1, value))))

def resolve_local(hass, binding, mappings, now):
    """Select an explicitly mapped HA zone by geometry, never friendly name.

    Unknown position, invalid zones and overlapping mapped zones fail closed.
    No automatic fallback to the home weather entity.
    """
    location = read_location(hass, binding, now)
    if not location.valid:
        return AmbientObservation(None, location.reason)
    if not isinstance(mappings, dict):
        return AmbientObservation(None, "ambient_invalid_mapping")
    matches = []
    for zone_id, source_id in mappings.items():
        if not isinstance(zone_id, str) or not zone_id.startswith("zone."):
            return AmbientObservation(None, "ambient_invalid_mapping")
        zone = hass.states.get(zone_id)
        if zone is None or zone.state in ("unknown", "unavailable"):
            continue
        try:
            lat, lon, radius = (float(zone.attributes[k]) for k in ("latitude", "longitude", "radius"))
            if not all(isfinite(v) for v in (lat,lon,radius)) or not -90 <= lat <= 90 or not -180 <= lon <= 180 or radius <= 0:
                continue
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
        if distance_meters(location.latitude, location.longitude, lat, lon) <= radius:
            matches.append(source_id)
    if len(matches) != 1:
        return AmbientObservation(None, "ambient_zone_ambiguous" if matches else "ambient_zone_unmapped")
    return read_ambient(hass, matches[0], now)


def evaluate_profile(hass, binding, options, activity, now):
    """Evaluate the optional temperature gate, without any network I/O."""
    from .ambient import evaluate_ambient
    mode = options.get("ambient_mode", "off")
    target = activity.get("temperature", 21)
    tolerance = options.get("ambient_tolerance", 10)
    if mode == "off" or activity.get("ambient_override") is True:
        return evaluate_ambient(enabled=mode != "off",
            override=activity.get("ambient_override") is True,
            target_celsius=target,tolerance_celsius=tolerance), None
    if mode == "fixed":
        observation = read_ambient(hass, options.get("ambient_entity"), now)
    elif mode == "zone":
        observation = resolve_local(hass, binding, options.get("ambient_zones", {}), now)
    elif mode == "met":
        from .met_runtime import cached_forecast
        observation = cached_forecast(hass, binding, options, now)
    else:
        observation = AmbientObservation(None, "ambient_invalid_mode")
    decision = evaluate_ambient(enabled=True,override=False,
        target_celsius=target,tolerance_celsius=tolerance,
        observation=observation.temperature_celsius,unit="°C",source_valid=observation.valid)
    return decision, observation
