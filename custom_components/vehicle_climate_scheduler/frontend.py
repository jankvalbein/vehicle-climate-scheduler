"""Register only the bundled VCS resource; never write YAML or raw storage."""
import logging
import re
from pathlib import Path
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from .const import DOMAIN, VERSION

_LOGGER = logging.getLogger(__name__)
CARD_URL = f"/{DOMAIN}/vehicle-climate-scheduler-card-{VERSION}.js"
_LEGACY = re.compile(r"/local/vehicle-climate-scheduler-card(?:-\d+\.\d+\.\d+)?\.js(?:\?v=[\w.\-]+)?")
_MANAGED = re.compile(r"/vehicle_climate_scheduler/vehicle-climate-scheduler-card-\d+\.\d+\.\d+\.js")

def is_vcs_resource(url):
    return isinstance(url, str) and bool(_LEGACY.fullmatch(url) or _MANAGED.fullmatch(url))

async def async_register_frontend(hass):
    """Run once per HA process, not once per vehicle profile."""
    if hass.http is None:
        return "manual"
    await hass.http.async_register_static_paths([
        StaticPathConfig(CARD_URL, str(Path(__file__).with_name("vehicle-climate-scheduler-card.js")), False)
    ])
    lovelace = hass.data.get("lovelace")
    resources = getattr(lovelace, "resources", None)
    if not isinstance(resources, ResourceStorageCollection):
        return "manual"
    # The public info method ensures lazy storage has been loaded before reading
    # or changing items. Never initialize an empty collection ourselves.
    await resources.async_get_info()
    matches = [item for item in resources.async_items() if is_vcs_resource(item.get("url"))]
    if len(matches) > 1:
        _LOGGER.warning("Multiple VCS dashboard resources found; leaving them unchanged. Keep only %s", CARD_URL)
        return "duplicate"
    if matches:
        item = matches[0]
        if item.get("url") != CARD_URL or item.get("type") != "module":
            await resources.async_update_item(item["id"], {"url": CARD_URL, "res_type": "module"})
    else:
        await resources.async_create_item({"url": CARD_URL, "res_type": "module"})
    return "managed"
