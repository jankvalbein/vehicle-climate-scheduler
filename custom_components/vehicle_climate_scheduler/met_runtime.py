"""Geographic forecast integration; no physical vehicle commands."""
from .const import DOMAIN, VERSION
from .location import read_location
from .ambient_source import AmbientObservation

def authorized(options, binding):
    return (options.get("ambient_mode") == "met"
            and options.get("met_confirmed") is True
            and bool(binding)
            and options.get("met_binding") == binding)

def shared_client(hass):
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from homeassistant.helpers.storage import Store
    from .met_client import MetClient
    key = DOMAIN + "_met_client"
    if key not in hass.data:
        hass.data[key] = MetClient(async_get_clientsession(hass),
            Store(hass, 1, DOMAIN + ".met_cache"),
            f"VehicleClimateScheduler/{VERSION} (https://github.com/jankvalbein/vehicle-climate-scheduler)")
    return hass.data[key]

def cached_forecast(hass, binding, options, now):
    if not authorized(options, binding):
        return AmbientObservation(None, "forecast_not_authorized")
    location = read_location(hass, binding, now)
    if not location.valid:
        return AmbientObservation(None, location.reason)
    client = hass.data.get(DOMAIN + "_met_client")
    if client is None:
        return AmbientObservation(None, "forecast_unavailable")
    return client.cached(location.latitude, location.longitude, now)

async def prefetch(hass, binding, options, now, permitted):
    if not authorized(options, binding) or not permitted():
        return AmbientObservation(None, "forecast_not_authorized")
    location = read_location(hass, binding, now)
    if not location.valid:
        return AmbientObservation(None, location.reason)
    return await shared_client(hass).refresh(location.latitude, location.longitude,
        now, permitted=permitted)
