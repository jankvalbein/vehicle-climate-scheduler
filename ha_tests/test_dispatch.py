from datetime import timedelta
from unittest.mock import AsyncMock, Mock, patch
import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from custom_components.vehicle_climate_scheduler.dispatch import dispatch_climate, stop_climate

MODULE = "custom_components.vehicle_climate_scheduler.dispatch"

@pytest.fixture
def adapter():
    binding = {"entity_id": "climate.test_car", "device_id": "test-device", "provider": "skoda", "generic_confirmed": True}
    row = {"vehicle_id": "pilot", "status": "dispatch_pending", "live_run": True,
           "climate_binding": binding, "temperature": 21,
           "departure": (dt_util.utcnow()+timedelta(minutes=15)).isoformat()}
    hass = Mock()
    state = Mock(state="off", attributes={"temperature":21,"hvac_action":"off"}, last_changed=dt_util.utcnow())
    hass.states.get.return_value = state
    hass.services.async_call = AsyncMock()
    return hass, binding, row, state

@pytest.mark.parametrize("reason", ["legacy", "provider", "unauthorized", "active", "expired", "ownership", "no_live"])
async def test_no_calls_when_invalid(adapter, reason):
    hass, binding, row, state = adapter
    if reason == "legacy": binding["provider"] = "myskoda"
    if reason == "provider": binding["provider"] = "tesla_fleet"
    if reason == "active": state.state = "heat_cool"
    if reason == "expired": row["departure"] = (dt_util.utcnow()-timedelta(seconds=1)).isoformat()
    if reason == "ownership": row["climate_binding"] = dict(binding, entity_id="climate.other")
    if reason == "no_live": row["live_run"] = False
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=21), pytest.raises(HomeAssistantError):
        await dispatch_climate(hass, binding, row, {}, lambda: reason != "unauthorized")
    hass.services.async_call.assert_not_awaited()

async def test_timeout_names_failed_action_and_never_retries(adapter):
    hass, binding, row, state = adapter
    hass.services.async_call.side_effect = TimeoutError()
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=21), pytest.raises(HomeAssistantError, match=r"climate.set_temperature timed out after 120 seconds"):
        await dispatch_climate(hass, binding, row, {}, lambda: True)
    assert hass.services.async_call.await_count == 1
    assert row["command_steps"][0]["status"] == "timeout"

async def test_revoked_after_command_does_not_retry(adapter):
    hass, binding, row, state = adapter
    permitted = True
    async def execute(*args, **kwargs):
        nonlocal permitted
        permitted = False
    hass.services.async_call.side_effect = execute
    with patch(MODULE+".validate_climate"), patch(MODULE+".skoda_reported_temperature", return_value=21), pytest.raises(HomeAssistantError, match="no longer authorized"):
        await dispatch_climate(hass, binding, row, {}, lambda: permitted)
    assert hass.services.async_call.await_count == 1

async def test_legacy_stop_never_sent(adapter):
    hass, binding, row, state = adapter
    binding["provider"] = "myskoda"
    with pytest.raises(HomeAssistantError, match="authorization"):
        await stop_climate(hass, binding, row, lambda: True)
    hass.services.async_call.assert_not_awaited()
