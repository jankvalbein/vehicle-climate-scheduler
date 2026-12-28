from contextlib import asynccontextmanager
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from custom_components.vehicle_climate_scheduler.dispatch import (
    climate_session_marker, dispatch_climate, stop_climate, same_vehicle,
    skoda_reported_temperature, climate_reported_off, physical_duration_valid,
)

MODULE = "custom_components.vehicle_climate_scheduler.dispatch"

@pytest.fixture
def official():
    binding = {"entity_id": "climate.test_car", "device_id": "device", "provider": "skoda", "generic_confirmed": True}
    row = {"vehicle_id": "profile", "status": "dispatch_pending", "live_run": True,
           "climate_binding": binding, "temperature": 23,
           "departure": (dt_util.utcnow()+timedelta(minutes=15)).isoformat()}
    hass = Mock()
    state = Mock(state="off", attributes={"temperature": 21, "hvac_action": "off"}, last_changed=dt_util.utcnow())
    hass.states.get.return_value = state
    hass.services.async_call = AsyncMock()
    return hass, binding, row, state

async def test_single_start_and_wait_for_polled_data(official):
    hass, binding, row, state = official
    timeouts = []
    reported = 21
    @asynccontextmanager
    async def record_timeout(seconds):
        timeouts.append(seconds)
        yield
    async def command(*args, **kwargs):
        state.state = "heat_cool"
        state.attributes["temperature"] = 23
    async def poll(_):
        nonlocal reported
        if state.attributes["hvac_action"] == "off":
            state.attributes["hvac_action"] = "heating"
        else:
            reported = 23
    hass.services.async_call.side_effect = command
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", side_effect=lambda *_: reported), patch("asyncio.timeout", side_effect=record_timeout), patch("asyncio.sleep", new_callable=AsyncMock, side_effect=poll) as wait:
        result = await dispatch_climate(hass, binding, row, {}, lambda: True)
    hass.services.async_call.assert_awaited_once_with("climate", "set_temperature", {"entity_id": binding["entity_id"], "temperature": 23, "hvac_mode": "heat_cool"}, blocking=True)
    assert wait.await_count == 2
    assert result["reported_state"] == "heat_cool"
    assert timeouts == [120, 360]
    assert row["command_steps"][0]["started_at"] <= row["start_confirmed_at"] <= result["observed_at"]
    assert "stop_confirmed_at" not in row

@pytest.mark.parametrize("reason", ["unknown_action", "optimistic_off", "missing_target", "unauthorized"])
async def test_start_refuses_unverified_preconditions(official, reason):
    hass, binding, row, state = official
    if reason == "unknown_action":
        state.attributes["hvac_action"] = None
    if reason == "optimistic_off":
        state.attributes["hvac_action"] = "heating"
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=None if reason == "missing_target" else 21), pytest.raises(HomeAssistantError):
        await dispatch_climate(hass, binding, row, {}, lambda: reason != "unauthorized")
    hass.services.async_call.assert_not_awaited()

async def test_stop_waits_for_reported_off(official):
    hass, binding, row, state = official
    state.state = "heat_cool"
    state.attributes.update(temperature=23, hvac_action="heating")
    row["session_marker"] = state.last_changed.isoformat()
    async def command(*args, **kwargs):
        state.state = "off"  # optimistic mode, old action
    async def poll(_):
        state.attributes["hvac_action"] = "off"
    hass.services.async_call.side_effect = command
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=23), patch("asyncio.sleep", new_callable=AsyncMock, side_effect=poll) as wait:
        assert await stop_climate(hass, binding, row, lambda: True) == "stop_reported_off"
    hass.services.async_call.assert_awaited_once_with("climate", "set_hvac_mode", {"entity_id": binding["entity_id"], "hvac_mode": "off"}, blocking=True)
    assert wait.await_count == 1
    assert row["command_steps"][-1]["started_at"] <= row["stop_requested_at"] <= row["stop_confirmed_at"]

@pytest.mark.parametrize("action,target", [("off",23), ("heating",22), (None,23)])
async def test_stop_refuses_unconfirmed_session(official, action, target):
    hass, binding, row, state = official
    state.state = "heat_cool"
    state.attributes.update(temperature=23, hvac_action=action)
    row["session_marker"] = state.last_changed.isoformat()
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=target), pytest.raises(HomeAssistantError, match="continuity"):
        await stop_climate(hass, binding, row, lambda: True)
    hass.services.async_call.assert_not_awaited()

def test_target_sensor_scoped_to_exact_device_and_config_entry(official):
    hass, binding, row, state = official
    def sensor(entity_id, value, unit="°C"):
        return SimpleNamespace(entity_id=entity_id, state=value, attributes={"unit_of_measurement": unit})
    climate_entry = SimpleNamespace(config_entry_id="entry")
    def registry_entry(device, config):
        return SimpleNamespace(platform="skoda", device_id=device, config_entry_id=config, translation_key="preset_temperature_value")
    entries = {binding["entity_id"]: climate_entry,
               "sensor.other": registry_entry("other", "entry"),
               "sensor.other_config": registry_entry("device", "other"),
               "sensor.target": registry_entry("device", "entry")}
    hass.states.async_all.return_value = [sensor("sensor.other", "26"), sensor("sensor.other_config", "25"), sensor("sensor.target", "73.4", "°F")]
    registry = Mock()
    registry.async_get.side_effect = entries.get
    with patch(MODULE+".er.async_get", return_value=registry):
        assert skoda_reported_temperature(hass, binding) == pytest.approx(23)
        hass.states.async_all.return_value.pop()
        assert skoda_reported_temperature(hass, binding) is None

def test_same_vin_across_integrations():
    vin = "TMBTEST123456789A"
    registry = Mock()
    registry.async_get.side_effect = {"old": SimpleNamespace(identifiers={("myskoda", vin)}),
        "new": SimpleNamespace(identifiers={("skoda", vin.lower())}),
        "different": SimpleNamespace(identifiers={("skoda","TMBTEST123456789B")})}.get
    with patch(MODULE+".dr.async_get", return_value=registry):
        assert same_vehicle(Mock(), "old", "new")
        assert not same_vehicle(Mock(), "old", "different")

@pytest.mark.parametrize("minutes,valid", [(9,False),(10,True),(30,True),(31,False)])
def test_official_duration(minutes, valid):
    assert physical_duration_valid({"provider":"skoda"}, minutes) is valid
