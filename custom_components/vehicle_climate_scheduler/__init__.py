"""Vehicle Climate Scheduler integration lifecycle."""
from homeassistant.const import Platform
from homeassistant.helpers import config_validation as cv
from homeassistant.exceptions import ConfigEntryError
from homeassistant.util import dt as dt_util
from .const import DOMAIN
from .ws import register
from homeassistant.helpers.start import async_at_started
from .frontend import async_register_frontend
import logging

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [Platform.SENSOR, Platform.CALENDAR, Platform.SWITCH]

async def async_setup(hass, config):
    register(hass)
    async def setup_frontend(_hass):
        try:
            status = await async_register_frontend(_hass)
            _hass.data[DOMAIN + '_frontend_status'] = status
            if status != 'managed':
                _LOGGER.warning('VCS frontend registration: %s; check dashboard resources', status)
        except Exception:
            _hass.data[DOMAIN + '_frontend_status'] = 'error'
            _LOGGER.exception('VCS frontend registration failed; scheduling remains independent')
    async_at_started(hass, setup_frontend)
    return True

def native_safety_options(options):
    """Upgrade without removing legacy restrictions or granting authorization."""
    return {**options, "native_safety": True}

async def async_setup_entry(hass, entry):
    if entry.options.get("native_safety") is not True:
        hass.config_entries.async_update_entry(entry, options=native_safety_options(entry.options))
    # Timezone data can require disk I/O on a cache miss. Resolve it before
    # forwarding any platforms and retain the object for all scheduling work.
    timezone_name = entry.options.get("timezone", hass.config.time_zone)
    zone = await dt_util.async_get_time_zone(timezone_name)
    if zone is None:
        raise ConfigEntryError("Invalid vehicle profile timezone")
    entry.runtime_data = {"vehicle_id": entry.entry_id, "timezone": zone}
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass, entry):
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        entry.runtime_data = {}
    return unloaded
