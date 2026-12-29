import asyncio
from datetime import timedelta
from unittest.mock import AsyncMock, patch
import pytest
from homeassistant.util import dt as dt_util
from homeassistant.setup import async_setup_component
from homeassistant.helpers.storage import Store
from pytest_homeassistant.common import MockConfigEntry

DOMAIN = "vehicle_climate_scheduler"
MODULE = "custom_components.vehicle_climate_scheduler"
ENTITY = "climate.test_car"
GUARD = "binary_sensor.car_in_use"
BINDING = {"entity_id": ENTITY, "device_id": "test-device", "provider": "skoda", "generic_confirmed": True}

@pytest.fixture
async def live(hass):
    hass.states.async_set(GUARD, "off")
    hass.states.async_set(ENTITY, "off", {"temperature": 21, "hvac_action": "off"})
    entry = MockConfigEntry(domain=DOMAIN, title="Live car",
        data={"name": "Live car", "climate_binding": BINDING},
        options={"mode": "live", "live_binding": BINDING, "live_guard": GUARD,
                 "country": "NO", "timezone": "Europe/Oslo",
                 "temperature_limits": {"min": 17, "max": 25, "step": .5}}, version=1)
    entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert entry.options["native_safety"] is True
    assert entry.options["live_guard"] == GUARD
    assert cal.safety.inhibited
    assert not cal._start_permitted()
    # Explicitly authorize the native switch, just as a user must after reload.
    from homeassistant.helpers import entity_registry as er
    switch_id = er.async_get(hass).async_get_entity_id("switch", DOMAIN, f"{entry.entry_id}_safety_inhibit")
    assert switch_id is not None
    await hass.services.async_call("switch", "turn_off", {"entity_id":switch_id}, blocking=True)
    assert not cal.safety.inhibited
    assert cal._start_permitted()
    departure = dt_util.utcnow() + timedelta(minutes=35)
    await cal.async_create_event(dtstart=departure, summary="Live")
    start = departure - timedelta(minutes=30)
    with patch(MODULE+".dispatch.skoda_reported_temperature", return_value=21):
        yield hass, entry, cal, start, departure
    await hass.config_entries.async_unload(entry.entry_id)

async def start_session(hass, cal, start):
    async def execute(hass, binding, row, limits, permitted):
        assert permitted()
        stored = await cal._store.async_load()
        assert stored["simulation_journal"][row["key"]]["status"] == "dispatch_pending"
        hass.states.async_set(ENTITY, "heat_cool", {"temperature": 21, "hvac_action": "heating"})
        return {"reported_state": "heat_cool"}
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock, side_effect=execute) as dispatch:
        await cal._live_tick(start-timedelta(seconds=1))
        dispatch.assert_not_awaited()
        await cal._live_tick(start)
        assert dispatch.await_count == 1
    assert cal._live_session["status"] == "live_running"

async def test_start_stop_and_no_duplicate(live):
    hass, entry, cal, start, departure = live
    await start_session(hass, cal, start)
    async def stop(hass, binding, row, permitted):
        assert permitted()
        stored = await cal._store.async_load()
        assert stored["simulation_journal"][row["key"]]["status"] == "live_stop_pending"
        return "stop_reported_off"
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock, side_effect=stop) as action:
        await cal._live_tick(departure-timedelta(seconds=1))
        action.assert_not_awaited()
        await cal._live_tick(departure)
        await cal._live_tick(departure+timedelta(seconds=15))
        assert action.await_count == 1
    assert next(iter(cal._journal.values()))["status"] == "stop_reported_off"

@pytest.mark.parametrize("state", ["on", "unknown", "unavailable"])
async def test_guard_blocks_start(live, state):
    hass, entry, cal, start, departure = live
    hass.states.async_set(GUARD, state)
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(start)
        dispatch.assert_not_awaited()
    assert next(iter(cal._journal.values()))["status"] == "live_skipped_guard"

@pytest.mark.parametrize("change", ["guard", "temperature", "off", "restart_session"])
async def test_manual_takeover_prevents_stop(live, change):
    hass, entry, cal, start, departure = live
    await start_session(hass, cal, start)
    if change == "guard":
        hass.states.async_set(GUARD, "on")
    elif change == "temperature":
        hass.states.async_set(ENTITY, "heat_cool", {"temperature": 22, "hvac_action": "heating"})
    elif change == "off":
        hass.states.async_set(ENTITY, "off", {"temperature": 21, "hvac_action": "off"})
    else:
        hass.states.async_set(ENTITY, "off", {"temperature": 21, "hvac_action": "off"})
        hass.states.async_set(ENTITY, "heat_cool", {"temperature": 21, "hvac_action": "heating"})
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock) as stop:
        await cal._live_tick(departure)
        stop.assert_not_awaited()
    assert cal._live_session is None
    assert next(iter(cal._journal.values()))["status"] in ("live_released", "live_already_off")

async def test_reload_relinquishes_session(live):
    hass, entry, cal, start, departure = live
    await start_session(hass, cal, start)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new = entry.runtime_data["calendar"]
    assert new._live_session is None
    assert not new.safety.inhibited
    assert new._start_permitted()
    assert next(iter(new._journal.values()))["status"] == "live_recovery_manual"
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock) as stop:
        await new._live_tick(departure)
        stop.assert_not_awaited()

async def test_invalid_duration_separate_from_guard(live):
    hass, entry, cal, start, departure = live
    cal._events[-1]["minutes"] = 5
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(departure-timedelta(minutes=5))
        dispatch.assert_not_awaited()
    assert next(iter(cal._journal.values()))["status"] == "live_skipped_duration"

async def test_uncertain_start_never_retried(live):
    hass, entry, cal, start, departure = live
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock, side_effect=TimeoutError("uncertain")) as dispatch:
        await cal._live_tick(start)
        await cal._live_tick(start+timedelta(seconds=15))
        assert dispatch.await_count == 1
    assert next(iter(cal._journal.values()))["status"] == "dispatch_uncertain"

async def test_missed_start_never_replayed(live):
    hass, entry, cal, start, departure = live
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(start+timedelta(seconds=31))
        dispatch.assert_not_awaited()

async def test_native_inhibit_blocks_start_even_with_external_guard_off(live):
    hass, entry, cal, start, departure = live
    from homeassistant.helpers import entity_registry as er
    switch_id = er.async_get(hass).async_get_entity_id("switch", DOMAIN, f"{entry.entry_id}_safety_inhibit")
    await hass.services.async_call("switch", "turn_on", {"entity_id":switch_id}, blocking=True)
    assert hass.states.get(GUARD).state == "off"
    assert cal.safety.inhibited
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(start)
        dispatch.assert_not_awaited()
    assert next(iter(cal._journal.values()))["status"] == "live_skipped_guard"

async def test_native_revocation_prevents_stop_after_rearm(live):
    hass, entry, cal, start, departure = live
    await start_session(hass, cal, start)
    from homeassistant.helpers import entity_registry as er
    switch_id = er.async_get(hass).async_get_entity_id("switch", DOMAIN, f"{entry.entry_id}_safety_inhibit")
    await hass.services.async_call("switch", "turn_on", {"entity_id":switch_id}, blocking=True)
    await hass.services.async_call("switch", "turn_off", {"entity_id":switch_id}, blocking=True)
    assert not cal.safety.inhibited
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock) as stop:
        await cal._live_tick(departure)
        stop.assert_not_awaited()
    assert cal._live_session is None
    assert next(iter(cal._journal.values()))["status"] == "live_released"


@pytest.mark.parametrize("ambient,override,guard,expected", [
    (11,False,"off","live_skipped_ambient"),
    (21,False,"off","live_skipped_ambient"),
    (31,False,"off","live_skipped_ambient"),
    (10,False,"off","live_running"),
    (32,False,"off","live_running"),
    (21,True,"off","live_running"),
    (None,False,"off","live_skipped_ambient"),
    (None,True,"off","live_running"),
    (21,True,"on","live_skipped_guard"),
])
async def test_live_ambient_policy(live, ambient, override, guard, expected):
    hass, entry, cal, start, departure = live
    source = "weather.test_ambient"
    hass.config_entries.async_update_entry(entry, options={
        **entry.options, "ambient_mode":"fixed", "ambient_entity":source,
        "ambient_tolerance":10,
    })
    cal._events[-1]["ambient_override"] = override
    if ambient is not None:
        hass.states.async_set(source,"cloudy",{"temperature":ambient,"temperature_unit":"°C"})
    hass.states.async_set(GUARD,guard)
    async def execute(hass, binding, row, limits, permitted):
        assert permitted()
        hass.states.async_set(ENTITY,"heat_cool",{"temperature":21,"hvac_action":"heating"})
        return {"reported_state":"heat_cool"}
    with patch(MODULE+".dispatch.dispatch_climate",new_callable=AsyncMock,side_effect=execute) as dispatch:
        await cal._live_tick(start)
        await cal._live_tick(start+timedelta(seconds=15))
        assert dispatch.await_count == int(expected=="live_running")
    row = next(iter(cal._journal.values()))
    assert row["status"] == expected
    stored = await cal._store.async_load()
    assert stored["simulation_journal"][row["key"]]["status"] == expected
    if expected == "live_skipped_ambient":
        assert row["ambient_reason"] == ("ambient_unavailable" if ambient is None else "ambient_within_tolerance")
    assert len(cal._calendar_events(start,departure+timedelta(minutes=1))) == 1

async def test_ambient_override_cannot_bypass_native_inhibit(live):
    hass, entry, cal, start, departure = live
    hass.config_entries.async_update_entry(entry,options={**entry.options,"ambient_mode":"fixed"})
    cal._events[-1]["ambient_override"] = True
    cal.safety.set_inhibited(True)
    with patch(MODULE+".dispatch.dispatch_climate",new_callable=AsyncMock) as dispatch:
        await cal._live_tick(start)
        dispatch.assert_not_awaited()
    assert next(iter(cal._journal.values()))["status"] == "live_skipped_guard"

@pytest.mark.parametrize("inhibited", [True, False])
async def test_native_preference_survives_reload(live, inhibited):
    hass, entry, cal, start, departure = live
    from homeassistant.helpers import entity_registry as er
    switch_id = er.async_get(hass).async_get_entity_id("switch", DOMAIN, f"{entry.entry_id}_safety_inhibit")
    await hass.services.async_call("switch", "turn_on" if inhibited else "turn_off",
        {"entity_id":switch_id}, blocking=True)
    assert cal.safety.inhibited is inhibited
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new = entry.runtime_data["calendar"]
    assert new.safety.inhibited is inhibited
    assert new._start_permitted() is (not inhibited)
    assert new._live_session is None
    assert new._live_armed_at is not None
    assert hass.states.get(switch_id).state == ("on" if inhibited else "off")

@pytest.mark.parametrize("inhibited", [True, False])
async def test_dependent_entities_refresh_when_calendar_finishes_last(live, inhibited):
    """Force the platform order that occurred in the release gate."""
    from homeassistant.helpers import entity_registry as er
    from custom_components.vehicle_climate_scheduler import calendar as calendar_platform
    from custom_components.vehicle_climate_scheduler.sensor import ProfileEntity
    from custom_components.vehicle_climate_scheduler.switch import SafetyInhibitSwitch

    hass, entry, cal, start, departure = live
    registry = er.async_get(hass)
    switch_id = registry.async_get_entity_id("switch", DOMAIN, f"{entry.entry_id}_safety_inhibit")
    status_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_status")
    await hass.services.async_call("switch", "turn_on" if inhibited else "turn_off",
        {"entity_id": switch_id}, blocking=True)

    switch_added = SafetyInhibitSwitch.async_added_to_hass
    sensor_added = ProfileEntity.async_added_to_hass
    calendar_setup = calendar_platform.async_setup_entry
    ready = asyncio.Event()
    added = set()

    async def add_switch(self):
        await switch_added(self)
        added.add("switch")
        if len(added) == 6:
            ready.set()

    async def add_sensor(self):
        await sensor_added(self)
        added.add(self._key)
        if len(added) == 6:
            ready.set()

    async def delayed_calendar(*args, **kwargs):
        await asyncio.wait_for(ready.wait(), timeout=5)
        assert hass.states.get(switch_id).state == "unavailable"
        assert hass.states.get(status_id).state == "unavailable"
        return await calendar_setup(*args, **kwargs)

    with patch.object(SafetyInhibitSwitch, "async_added_to_hass", add_switch), \
         patch.object(ProfileEntity, "async_added_to_hass", add_sensor), \
         patch.object(calendar_platform, "async_setup_entry", delayed_calendar):
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()

    new = entry.runtime_data["calendar"]
    assert new.safety.inhibited is inhibited
    assert new._start_permitted() is (not inhibited)
    assert hass.states.get(switch_id).state == ("on" if inhibited else "off")
    assert hass.states.get(status_id).state == "live"


async def test_saved_permission_for_other_vehicle_is_rejected(live):
    hass, entry, cal, start, departure = live
    await cal._safety_store.async_save({"binding":{**BINDING,"device_id":"different-car"},"inhibited":False})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new = entry.runtime_data["calendar"]
    assert new.safety.inhibited
    assert not new._start_permitted()


def enable_met(hass, entry):
    hass.config_entries.async_update_entry(entry, options={**entry.options,
        "ambient_mode":"met", "ambient_tolerance":10,
        "met_confirmed":True, "met_binding":BINDING})

@pytest.mark.parametrize("temperature,expected", [(20,"live_skipped_ambient"),(0,"dispatch_uncertain"),(None,"live_skipped_ambient")])
async def test_met_cached_decision(live, temperature, expected):
    from custom_components.vehicle_climate_scheduler.ambient_source import AmbientObservation
    hass, entry, cal, start, departure = live
    enable_met(hass, entry)
    with patch(MODULE+".met_runtime.cached_forecast", return_value=AmbientObservation(temperature,"forecast_estimate" if temperature is not None else "forecast_unavailable")), patch(MODULE+".met_runtime.prefetch", new_callable=AsyncMock) as fetch, patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock, side_effect=TimeoutError("test")) as dispatch:
        await cal._live_tick(start)
        assert dispatch.await_count == (1 if temperature == 0 else 0)
        fetch.assert_not_awaited()
    row = next(iter(cal._journal.values()))
    assert row["status"] == expected
    assert row["ambient_source_mode"] == "met"
    assert "latitude" not in row and "longitude" not in row

async def test_met_without_consent_never_starts(live):
    hass, entry, cal, start, departure = live
    hass.config_entries.async_update_entry(entry, options={**entry.options,"ambient_mode":"met"})
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch, patch(MODULE+".met_runtime.prefetch", new_callable=AsyncMock) as fetch:
        cal._schedule_met_prefetch(start-timedelta(minutes=2))
        await cal._live_tick(start)
        dispatch.assert_not_awaited()
        fetch.assert_not_awaited()
    assert next(iter(cal._journal.values()))["ambient_source_reason"] == "forecast_not_authorized"

@pytest.mark.parametrize("mode,override,guard", [("off",False,"off"),("fixed",False,"off"),("zone",False,"off"),("met",True,"off"),("met",False,"on")])
async def test_prefetch_not_requested_when_unnecessary(live, mode, override, guard):
    hass, entry, cal, start, departure = live
    enable_met(hass, entry)
    hass.config_entries.async_update_entry(entry, options={**entry.options,"ambient_mode":mode})
    cal._events[-1]["ambient_override"] = override
    hass.states.async_set(GUARD,guard)
    with patch(MODULE+".met_runtime.prefetch", new_callable=AsyncMock) as fetch:
        cal._schedule_met_prefetch(start-timedelta(minutes=2))
        assert cal._met_task is None
        fetch.assert_not_awaited()

@pytest.mark.parametrize("change", ["none","inhibit","guard","location","consent","removed"])
async def test_met_prefetch_permission_rechecked(live, change):
    from custom_components.vehicle_climate_scheduler.location import VehicleLocation
    hass, entry, cal, start, departure = live
    enable_met(hass, entry)
    async def refresh(hass, binding, options, now, permitted):
        assert permitted()
        if change == "inhibit":
            cal.safety.set_inhibited(True)
        elif change == "guard":
            hass.states.async_set(GUARD,"on")
        elif change == "location":
            reader.return_value = VehicleLocation(61,10)
        elif change == "consent":
            hass.config_entries.async_update_entry(entry,options={**entry.options,"met_confirmed":False})
        elif change == "removed":
            cal._events.clear()
        assert permitted() is (change == "none")
    with patch(MODULE+".location.read_location",return_value=VehicleLocation(60,10)) as reader, patch(MODULE+".met_runtime.prefetch",new_callable=AsyncMock,side_effect=refresh) as fetch:
        cal._schedule_met_prefetch(start-timedelta(minutes=2))
        assert cal._met_task is not None
        await cal._met_task
        fetch.assert_awaited_once()


def options_input(mode="off", **changes):
    return {"country":"NO","timezone":"Europe/Oslo","minimum":17,
        "maximum":25,"step":.5,"default_temperature":21,"default_minutes":20,
        "mode":"live","live_guard":GUARD,"live_confirmed":False,
        "ambient_mode":mode, **changes}

async def open_options(hass, entry):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["step_id"] == "init"
    fields = {str(k) for k in result["data_schema"].schema}
    assert "ambient_mode" in fields
    assert "ambient_entity" not in fields and "ambient_tolerance" not in fields
    return result["flow_id"]

@pytest.mark.parametrize("change", ["guard","binding","mode","native"])
def test_physical_approval_scope(change):
    from custom_components.vehicle_climate_scheduler.config_flow import physical_approval_retained
    options = {"mode":"live","live_binding":BINDING,"live_guard":GUARD,"native_safety":True}
    assert physical_approval_retained(options,BINDING,GUARD)
    if change == "guard":
        assert not physical_approval_retained(options,BINDING,"")
    elif change == "binding":
        assert not physical_approval_retained(options,{**BINDING,"device_id":"other"},GUARD)
    elif change == "mode":
        assert not physical_approval_retained({**options,"mode":"off"},BINDING,GUARD)
    else:
        assert not physical_approval_retained({**options,"native_safety":False},BINDING,GUARD)

async def test_options_retains_live_approval(live):
    hass, entry, cal, start, departure = live
    with patch(MODULE+".config_flow.validate_climate",return_value={"min":17,"max":25,"step":.5}), patch(MODULE+".config_flow.validate_temperature"), patch(MODULE+".config_flow.skoda_reported_temperature",return_value=21):
        flow = await open_options(hass,entry)
        result = await hass.config_entries.options.async_configure(flow,options_input())
        assert result["type"] == "create_entry"
        await hass.async_block_till_done()
    assert entry.options["mode"] == "live"
    assert entry.options["live_guard"] == GUARD
    assert entry.options["default_minutes"] == 20
    assert not entry.runtime_data["calendar"].safety.inhibited

async def test_options_requires_confirmation_for_guard_change(live):
    hass, entry, cal, start, departure = live
    flow = await open_options(hass,entry)
    result = await hass.config_entries.options.async_configure(flow,options_input(live_guard=""))
    assert result["errors"]["mode"] == "live_requirements"
    assert entry.options["live_guard"] == GUARD

@pytest.mark.parametrize("mode,step,fields", [
    ("fixed","ambient_fixed",{"ambient_entity","ambient_tolerance"}),
    ("zone","ambient_zone_settings",{"ambient_tolerance"}),
    ("met","ambient_met",{"met_confirmed","ambient_tolerance"})])
async def test_options_mode_specific_fields(live,mode,step,fields):
    hass, entry, cal, start, departure = live
    hass.states.async_set("weather.test","cloudy",{"temperature":5,"temperature_unit":"°C"})
    with patch(MODULE+".config_flow.vehicle_tracker",return_value="device_tracker.test"), patch(MODULE+".config_flow.validate_climate",return_value={"min":17,"max":25,"step":.5}), patch(MODULE+".config_flow.validate_temperature"), patch(MODULE+".config_flow.skoda_reported_temperature",return_value=21), patch(MODULE+".met_runtime.shared_client") as client:
        flow = await open_options(hass,entry)
        result = await hass.config_entries.options.async_configure(flow,options_input(mode))
        assert result["step_id"] == step
        assert {str(k) for k in result["data_schema"].schema} == fields
        assert entry.options.get("ambient_mode","off") == "off"
        if mode == "met":
            result = await hass.config_entries.options.async_configure(flow,{"met_confirmed":False,"ambient_tolerance":8})
            assert result["errors"]["met_confirmed"] == "met_consent_required"
            result = await hass.config_entries.options.async_configure(flow,{"met_confirmed":True,"ambient_tolerance":8})
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            assert entry.options["met_binding"] == BINDING
            assert entry.options["met_confirmed"] is True
            assert entry.options["ambient_tolerance"] == 8
        elif mode == "fixed":
            result = await hass.config_entries.options.async_configure(flow,{"ambient_entity":"weather.test","ambient_tolerance":8})
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            assert entry.options["ambient_entity"] == "weather.test"
            assert entry.options["ambient_tolerance"] == 8
        else:
            hass.states.async_set("zone.test","0",{"latitude":60,"longitude":10,"radius":100})
            result = await hass.config_entries.options.async_configure(flow,{"ambient_tolerance":8})
            assert result["step_id"] == "ambient_zones"
            result = await hass.config_entries.options.async_configure(flow,{"zone.test":"weather.test"})
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            assert entry.options["ambient_zones"] == {"zone.test":"weather.test"}
        client.assert_not_called()
    assert entry.options["ambient_mode"] == mode


async def recurring_activity(cal):
    departure = dt_util.utcnow()+timedelta(days=2)
    local = departure.astimezone(cal._zone)
    await cal.async_create_event(dtstart=departure,summary="Weekly control",
        rrule="FREQ=WEEKLY;BYDAY="+["MO","TU","WE","TH","FR","SA","SU"][local.weekday()])
    event = cal._events[-1]
    # Include holidays so this test is independent of the actual date of CI.
    event["holiday_policy"]="include_all"
    return event["uid"],local.date().isoformat(),departure

async def test_activity_controls_persist_and_keep_other_occurrences(live):
    hass,entry,cal,start,departure=live
    uid,day,when=await recurring_activity(cal)
    original=next(e.copy() for e in cal._events if e["uid"]==uid)
    await cal.control_activity(uid,"cancel",day)
    assert any(r["uid"]==uid and r["recurrence_id"]==day and r["status"]=="cancelled" for r in cal.management_departures())
    assert not any(o.uid==uid and o.recurrence_id==day for o in cal._calendar_events(when-timedelta(hours=1),when+timedelta(hours=1)))
    assert any(o.uid==uid for o in cal._calendar_events(when+timedelta(days=6),when+timedelta(days=8)))
    await cal.control_activity(uid,"pause",(when.astimezone(cal._zone).date()+timedelta(days=7)).isoformat())
    await cal.control_activity(uid,"disable")
    await cal.control_activity(uid,"enable")
    await cal.control_activity(uid,"resume")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new=entry.runtime_data["calendar"]
    saved=next(e for e in new._events if e["uid"]==uid)
    assert saved["cancelled_dates"]==[day]
    assert saved["enabled"] is True
    assert saved["start"]==original["start"]
    assert saved["weekdays"]==original["weekdays"]
    assert not saved.get("paused_until")
    await new.control_activity(uid,"restore",day)
    assert any(o.uid==uid and o.recurrence_id==day for o in new._calendar_events(when-timedelta(hours=1),when+timedelta(hours=1)))

@pytest.mark.parametrize("action",["cancel","pause","disable"])
async def test_activity_control_blocks_physical_start(live,action):
    hass,entry,cal,start,departure=live
    uid,day,when=await recurring_activity(cal)
    await cal.control_activity(uid,action,day)
    planned=when-timedelta(minutes=30)
    with patch(MODULE+".dispatch.dispatch_climate",new_callable=AsyncMock) as dispatch:
        await cal._live_tick(planned)
        dispatch.assert_not_awaited()

async def test_activity_control_does_not_send_stop(live):
    hass,entry,cal,start,departure=live
    await start_session(hass,cal,start)
    uid=cal._events[0]["uid"]
    with patch(MODULE+".dispatch.stop_climate",new_callable=AsyncMock) as stop:
        await cal.control_activity(uid,"disable")
        stop.assert_not_awaited()
    assert cal._live_session is not None

async def test_activity_control_rejects_foreign_identity(live):
    from homeassistant.exceptions import HomeAssistantError
    hass,entry,cal,start,departure=live
    with pytest.raises(HomeAssistantError):
        await cal.control_activity("other:uid","disable")

async def test_activity_pause_persists_reload(live):
    hass,entry,cal,start,departure=live
    uid,day,when=await recurring_activity(cal)
    await cal.control_activity(uid,"pause",day)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    new=entry.runtime_data["calendar"]
    assert any(r["uid"]==uid and r["recurrence_id"]==day and r["status"]=="paused" for r in new.management_departures())
    assert any(o.uid==uid for o in new._calendar_events(when+timedelta(days=6),when+timedelta(days=8)))


async def test_management_overview_includes_later_activity(live):
    hass,entry,cal,start,departure=live
    early=dt_util.utcnow()+timedelta(days=2)
    await cal.async_create_event(dtstart=early,summary="Daily",rrule="FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR,SA,SU")
    daily=cal._events[-1]
    daily["holiday_policy"]="include_all"
    await cal.async_create_event(dtstart=early+timedelta(days=90),summary="Later")
    later=cal._events[-1]
    rows=cal.management_departures()
    assert any(r["uid"]==later["uid"] for r in rows)
    assert sum(r["uid"]==daily["uid"] for r in rows)>1
    assert len({(r["uid"],r["departure"]) for r in rows})==len(rows)
    assert rows==sorted(rows,key=lambda r:r["departure"])

async def test_cancel_date_outside_overview_and_restore(live):
    hass,entry,cal,start,departure=live
    uid,day,when=await recurring_activity(cal)
    later=when+timedelta(weeks=40)
    target=later.astimezone(cal._zone).date().isoformat()
    await cal.control_activity(uid,"cancel",target)
    assert not any(o.uid==uid and o.recurrence_id==target for o in cal._calendar_events(later-timedelta(hours=2),later+timedelta(hours=2)))
    await cal.control_activity(uid,"restore",target)
    assert any(o.uid==uid and o.recurrence_id==target for o in cal._calendar_events(later-timedelta(hours=2),later+timedelta(hours=2)))

async def test_cancel_invalid_weekday_rejected(live):
    from homeassistant.exceptions import HomeAssistantError
    hass,entry,cal,start,departure=live
    uid,day,when=await recurring_activity(cal)
    invalid=(when.astimezone(cal._zone).date()+timedelta(days=1)).isoformat()
    with pytest.raises(HomeAssistantError,match="occurrence_already_started_or_invalid"):
        await cal.control_activity(uid,"cancel",invalid)
    assert not next(e for e in cal._events if e["uid"]==uid).get("cancelled_dates")


async def test_management_windows_keep_active_after_many_suppressed_occurrences(live):
    hass,entry,cal,start,departure=live
    early=dt_util.utcnow()+timedelta(days=2)
    await cal.async_create_event(dtstart=early,summary="Daily paused",rrule="FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR,SA,SU")
    daily=cal._events[-1]
    daily["holiday_policy"]="include_all"
    uid=daily["uid"]
    until=(early.astimezone(cal._zone).date()+timedelta(days=60)).isoformat()
    await cal.control_activity(uid,"pause",until)
    await cal.async_create_event(dtstart=early+timedelta(days=100),summary="Later active")
    later=cal._events[-1]["uid"]
    rows=cal.management_departures()
    paused=[r for r in rows if r["uid"]==uid and r["status"]=="paused"]
    active=[r for r in rows if r["uid"]==uid and r["status"]=="scheduled"]
    assert len(paused)==30
    assert active and active[0]["recurrence_id"]>until
    assert any(r["uid"]==later and r["status"]=="scheduled" for r in rows)
    assert len({(r["uid"],r["departure"]) for r in rows})==len(rows)
    assert rows==sorted(rows,key=lambda r:r["departure"])

def set_return(cal, departure, offset):
    """Add a second leg to the same saved activity, preserving first-leg key."""
    back = departure+timedelta(minutes=offset)
    local = back.astimezone(cal._zone)
    original = departure.astimezone(cal._zone)
    cal._events[0].update(return_time=local.time().isoformat(),
                          return_day_offset=(local.date()-original.date()).days)
    return back

async def test_round_trip_live_legs_have_independent_journal_and_no_duplicate(live):
    hass, entry, cal, start, departure = live
    back = set_return(cal, departure, 90)
    uid = cal._events[0]["uid"]
    anchor = departure.astimezone(cal._zone).date().isoformat()
    await start_session(hass, cal, start)
    assert cal._live_session["key"] == uid+"|"+departure.isoformat()
    async def stop(hass, binding, row, permitted):
        assert permitted()
        hass.states.async_set(ENTITY, "off", {"temperature":21,"hvac_action":"off"})
        return "stop_reported_off"
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock, side_effect=stop) as action:
        await cal._live_tick(departure)
        assert action.await_count == 1
    await start_session(hass, cal, back-timedelta(minutes=30))
    assert cal._live_session["key"] == uid+"|"+anchor+"|return"
    with patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock, side_effect=stop) as action:
        await cal._live_tick(back)
        await cal._live_tick(back+timedelta(seconds=15))
        assert action.await_count == 1
    assert len(cal._journal)==2
    assert all(row["status"]=="stop_reported_off" for row in cal._journal.values())

async def test_overlapping_return_never_preempts_outbound_session(live):
    hass, entry, cal, start, departure = live
    back = set_return(cal, departure, 10)
    await start_session(hass, cal, start)
    outbound_key = cal._live_session["key"]
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch, patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock) as stop:
        await cal._live_tick(back-timedelta(minutes=30))
        dispatch.assert_not_awaited()
        stop.assert_not_awaited()
        assert cal._live_session["key"] == outbound_key

async def test_permanent_deletion_does_not_stop_active_session_or_restart_it(live):
    hass, entry, cal, start, departure = live
    await start_session(hass, cal, start)
    uid = cal._events[0]["uid"]
    row = cal._live_session
    async def stop(hass, binding, current, permitted):
        assert current is row
        assert permitted()
        return "stop_reported_off"
    with patch(MODULE+".dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch, patch(MODULE+".dispatch.stop_climate", new_callable=AsyncMock, side_effect=stop) as action:
        await cal.async_delete_event(uid)
        action.assert_not_awaited()
        dispatch.assert_not_awaited()
        assert cal._live_session is row
        assert cal._journal[row["key"]] is row
        assert not cal._events
        await cal._live_tick(departure)
        assert action.await_count == 1
        await cal._live_tick(departure+timedelta(seconds=15))
        assert action.await_count == 1
        dispatch.assert_not_awaited()
    assert cal._journal[row["key"]]["status"] == "stop_reported_off"
