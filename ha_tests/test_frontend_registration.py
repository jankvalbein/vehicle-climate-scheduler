from unittest.mock import AsyncMock, MagicMock
import pytest
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.helpers.storage import Store
from custom_components.vehicle_climate_scheduler.frontend import CARD_URL, async_register_frontend, is_vcs_resource

@pytest.mark.parametrize("url,expected", [
    ("/local/vehicle-climate-scheduler-card.js?v=0112",True),
    ("/local/vehicle-climate-scheduler-card-0.1.12.js",True),
    (CARD_URL,True),
    ("/local/other.js",False),
    ("https://example.org/local/vehicle-climate-scheduler-card.js",False),
    ("/local/vehicle-climate-scheduler-card-backup.js",False),
])
def test_resource_identity(url,expected):
    assert is_vcs_resource(url) is expected

@pytest.mark.parametrize("legacy", [False,True])
async def test_registration_preserves_resources(hass,legacy):
    from homeassistant.components.lovelace.dashboard import LovelaceStorage
    # Use the actual collection implementation with a real HA Store.
    resources = ResourceStorageCollection(hass, LovelaceStorage(hass, None))
    await resources.async_get_info()
    other = await resources.async_create_item({"url":"/local/unrelated.js","res_type":"module"})
    old = await resources.async_create_item({"url":"/local/vehicle-climate-scheduler-card.js?v=0112","res_type":"module"}) if legacy else None
    hass.data["lovelace"] = MagicMock(resources=resources)
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    assert await async_register_frontend(hass) == "managed"
    items = resources.async_items()
    assert len(items)==2
    assert other in items
    current = next(item for item in items if item["url"]==CARD_URL)
    assert current["type"]=="module"
    if old:
        assert current["id"]==old["id"]

async def test_non_storage_not_modified(hass):
    resources=MagicMock()
    hass.data["lovelace"]=MagicMock(resources=resources)
    hass.http=MagicMock(async_register_static_paths=AsyncMock())
    assert await async_register_frontend(hass)=="manual"
    resources.async_create_item.assert_not_called()
    resources.async_update_item.assert_not_called()


async def test_existing_storage_loaded_before_migration(hass):
    from homeassistant.components.lovelace.dashboard import LovelaceStorage
    resources=ResourceStorageCollection(hass,LovelaceStorage(hass,None))
    original={"id":"unrelated","url":"/local/other.js","type":"module"}
    legacy={"id":"vcs","url":"/local/vehicle-climate-scheduler-card.js?v=0112","type":"module"}
    await resources.store.async_save({"items":[original,legacy]})
    assert not resources.loaded
    hass.data["lovelace"]=MagicMock(resources=resources)
    hass.http=MagicMock(async_register_static_paths=AsyncMock())
    assert await async_register_frontend(hass)=="managed"
    assert resources.loaded
    assert original in resources.async_items()
    assert {"id":"vcs","url":CARD_URL,"type":"module"} in resources.async_items()
    assert len(resources.async_items())==2

async def test_duplicate_resources_left_intact(hass):
    from homeassistant.components.lovelace.dashboard import LovelaceStorage
    resources=ResourceStorageCollection(hass,LovelaceStorage(hass,None))
    await resources.store.async_save({"items":[
        {"id":"old","url":"/local/vehicle-climate-scheduler-card.js?v=0112","type":"module"},
        {"id":"new","url":CARD_URL,"type":"module"}]})
    hass.data["lovelace"]=MagicMock(resources=resources)
    hass.http=MagicMock(async_register_static_paths=AsyncMock())
    assert await async_register_frontend(hass)=="duplicate"
    assert len(resources.async_items())==2
    assert {item["id"] for item in resources.async_items()}=={"old","new"}


async def test_current_resource_not_recreated(hass):
    from homeassistant.components.lovelace.dashboard import LovelaceStorage
    resources=ResourceStorageCollection(hass,LovelaceStorage(hass,None))
    await resources.store.async_save({"items":[{"id":"current","url":CARD_URL,"type":"module"}]})
    hass.data["lovelace"]=MagicMock(resources=resources)
    hass.http=MagicMock(async_register_static_paths=AsyncMock())
    assert await async_register_frontend(hass)=="managed"
    assert resources.async_items()==[{"id":"current","url":CARD_URL,"type":"module"}]

async def test_integration_setup_registers_frontend(hass):
    from unittest.mock import patch
    from homeassistant.components.lovelace.dashboard import LovelaceStorage
    from custom_components.vehicle_climate_scheduler import async_setup
    resources=ResourceStorageCollection(hass,LovelaceStorage(hass,None))
    await resources.store.async_save({"items":[{"id":"old","url":"/local/vehicle-climate-scheduler-card.js?v=0112","type":"module"}]})
    hass.data["lovelace"]=MagicMock(resources=resources)
    hass.http=MagicMock(async_register_static_paths=AsyncMock())
    with patch("custom_components.vehicle_climate_scheduler.register"):
        assert await async_setup(hass,{})
        await hass.async_block_till_done()
    assert hass.data["vehicle_climate_scheduler_frontend_status"]=="managed"
    assert resources.async_items()==[{"id":"old","url":CARD_URL,"type":"module"}]
    hass.http.async_register_static_paths.assert_awaited_once()

async def test_frontend_failure_does_not_fail_setup(hass):
    from unittest.mock import patch
    from custom_components.vehicle_climate_scheduler import async_setup
    with patch("custom_components.vehicle_climate_scheduler.register"), patch(
        "custom_components.vehicle_climate_scheduler.async_register_frontend",
        new_callable=AsyncMock,side_effect=RuntimeError("test failure")):
        assert await async_setup(hass,{})
        await hass.async_block_till_done()
    assert hass.data["vehicle_climate_scheduler_frontend_status"]=="error"
