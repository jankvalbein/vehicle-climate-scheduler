from datetime import datetime, timedelta, timezone
from homeassistant.helpers.storage import Store
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry

DOMAIN = "vehicle_climate_scheduler"

async def test_legacy_profile_reload(hass):
    entry = MockConfigEntry(domain=DOMAIN, title="Test car", data={"name": "Test car"}, version=1)
    entry.add_to_hass(hass)
    start = datetime(2027, 5, 17, 6, tzinfo=timezone.utc)
    event = {"uid": entry.entry_id + ":legacy", "summary": "Work", "start": start.isoformat(), "end": (start + timedelta(minutes=1)).isoformat(), "temperature": 21, "minutes": 20}
    binding = {"entity_id": "climate.test_car", "device_id": "legacy-device", "provider": "myskoda", "generic_confirmed": True}
    limits = {"min": 17, "max": 25, "step": .5}
    journal = {"legacy-key": {"key": "legacy-key", "vehicle_id": entry.entry_id, "status": "simulated", "departure": start.isoformat(), "recorded_at": (start - timedelta(minutes=20)).isoformat()}}
    ignored = ["constitution_day"]
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures")
    await store.async_save({"vehicle_id": entry.entry_id, "events": [event], "climate_binding": binding, "temperature_limits": limits, "simulation_journal": journal, "ignored_holidays": ignored})
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert entry.state.value == "loaded"
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert entry.data["climate_binding"] == binding
    assert entry.options["temperature_limits"] == limits
    assert cal._events == [event]
    assert cal._journal == journal
    assert cal._profile.ignored_holidays == frozenset(ignored)
    assert cal.default_temperature() == 21
    assert cal._default_minutes == 30
    assert cal.extra_state_attributes["dispatch_enabled"] is False
    hass.config_entries.async_update_entry(entry, data={**entry.data, "climate_binding": {}}, options={**entry.options, "default_temperature": 22, "default_minutes": 45})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new_cal = entry.runtime_data["calendar"]
    assert new_cal is not cal
    assert not cal._active
    assert new_cal._climate_binding == {}
    assert new_cal._events == [event]
    assert new_cal._journal == journal
    assert new_cal._profile.ignored_holidays == frozenset(ignored)
    assert new_cal.default_temperature() == 22
    assert new_cal._default_minutes == 45
    await new_cal.async_create_event(dtstart=start + timedelta(days=1), summary="New")
    assert new_cal._events[-1]["temperature"] == 22
    assert new_cal._events[-1]["minutes"] == 45
    assert new_cal._events[0] == event
    assert await hass.config_entries.async_unload(entry.entry_id)

async def test_native_options_and_reconfigure(hass):
    from homeassistant.config_entries import SOURCE_USER, SOURCE_RECONFIGURE
    from homeassistant.data_entry_flow import FlowResultType
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] == FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Native car", "entity_id": "", "confirmed": False})
    assert result["type"] == FlowResultType.CREATE_ENTRY
    entry = result["result"]
    await hass.async_block_till_done()
    assert entry.state.value == "loaded"
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == FlowResultType.FORM
    options = {"country": "NO", "timezone": "Europe/Oslo", "minimum": 17, "maximum": 25, "step": .5, "default_temperature": 22, "default_minutes": 40, "mode": "off"}
    result = await hass.config_entries.options.async_configure(result["flow_id"], options)
    assert result["type"] == FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["default_minutes"] == 40
    assert entry.runtime_data["calendar"].default_temperature() == 22
    assert entry.runtime_data["calendar"]._profile.timezone_name == "Europe/Oslo"
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_RECONFIGURE, "entry_id": entry.entry_id})
    assert result["type"] == FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"entity_id": "", "confirmed": False})
    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.data["climate_binding"] == {}
    assert entry.options["default_minutes"] == 40
    assert await hass.config_entries.async_unload(entry.entry_id)

async def test_unloaded_legacy_reservation(hass):
    from unittest.mock import patch
    from custom_components.vehicle_climate_scheduler.config_flow import migrate_legacy_bindings, choices
    entry = MockConfigEntry(domain=DOMAIN, title="Unloaded legacy", data={"name": "Unloaded legacy"}, version=1)
    entry.add_to_hass(hass)
    binding = {"entity_id": "climate.test_car", "device_id": "legacy-device", "provider": "myskoda", "generic_confirmed": True}
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures")
    await store.async_save({"vehicle_id": entry.entry_id, "climate_binding": binding})
    await migrate_legacy_bindings(hass)
    assert entry.data["climate_binding"] == binding
    assert entry.state.value != "loaded"
    candidate = {**binding, "provider": "skoda", "available": True}
    with patch("custom_components.vehicle_climate_scheduler.config_flow.climate_candidates", return_value=[candidate]):
        assert choices(hass) == {}
        assert binding["entity_id"] in choices(hass, entry.entry_id)
        hass.config_entries.async_update_entry(entry, data={**entry.data, "climate_binding": {}})
        await migrate_legacy_bindings(hass)
        assert entry.data["climate_binding"] == {}
        assert binding["entity_id"] in choices(hass)
