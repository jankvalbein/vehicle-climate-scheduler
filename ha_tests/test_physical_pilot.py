from datetime import timedelta
import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from unittest.mock import AsyncMock, patch
from homeassistant.util import dt as dt_util
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry

DOMAIN = "vehicle_climate_scheduler"
MODULE = "custom_components.vehicle_climate_scheduler"

async def test_retired_binding_fails_closed(hass):
    binding = {"entity_id":"climate.old_car","device_id":"legacy-device","provider":"myskoda","generic_confirmed":True}
    hass.states.async_set("binary_sensor.guard","off")
    entry = MockConfigEntry(domain=DOMAIN, title="Legacy", data={"name":"Legacy","climate_binding":binding},
        options={"mode":"live","live_binding":binding,"live_guard":"binary_sensor.guard"}, version=1)
    entry.add_to_hass(hass)
    departure = dt_util.utcnow()+timedelta(minutes=35)
    legacy_event = {"uid": entry.entry_id+":legacy", "summary":"Legacy",
        "start":departure.isoformat(), "end":(departure+timedelta(minutes=1)).isoformat(),
        "temperature":21, "minutes":30}
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures").async_save({
        "vehicle_id":entry.entry_id, "events":[legacy_event], "climate_binding":binding})
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    with pytest.raises(HomeAssistantError, match="invalid_planning_duration"):
        await cal.async_create_event(dtstart=departure, summary="New legacy activity")
    assert cal._events == [legacy_event]
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(departure-timedelta(minutes=30))
        dispatch.assert_not_awaited()
    assert not cal.extra_state_attributes["dispatch_enabled"]
    assert cal._events
    assert not hasattr(cal,"arm_physical_pilot")
    await hass.config_entries.async_unload(entry.entry_id)
