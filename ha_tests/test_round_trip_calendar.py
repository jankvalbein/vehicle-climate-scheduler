"""Round-trip persistence, controls and dispatch journal compatibility."""
from datetime import datetime, timedelta, timezone
from homeassistant.exceptions import HomeAssistantError
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry
import pytest
from custom_components.vehicle_climate_scheduler.simulation import due_records

DOMAIN = "vehicle_climate_scheduler"

async def setup_calendar(hass):
    entry = MockConfigEntry(domain=DOMAIN, title="Round trip test", data={"name": "Round trip test"},
        options={"mode": "simulation", "timezone": "Europe/Oslo", "country": "NO",
                 "temperature_limits": {"min":16,"max":30,"step":0.5}})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert entry.state.value == "loaded"
    return entry, entry.runtime_data["calendar"]

async def add_trip(cal, day, recurring=False, back="20:15", offset=0):
    await cal.save_departure("", "Climbing", day.isoformat(), "18:00",
        [1,2,3,4,5,6,7] if recurring else [], (day+timedelta(days=1)).isoformat() if recurring else "",
        23, 30, True, "include_all", [], return_time=back, return_day_offset=offset)
    return cal._events[-1]["uid"]

async def test_round_trip_persistence_and_independent_controls(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    uid = await add_trip(cal, day, True, "02:00", 1)
    anchor = day.isoformat()
    def rows(calendar):
        return [r for r in calendar.management_departures() if r["uid"] == uid and r["recurrence_id"] == anchor]
    assert [r["leg"] for r in rows(cal)] == ["outbound", "return"]
    assert [r["occurrence_id"] for r in rows(cal)] == [uid+"|"+anchor, uid+"|"+anchor+"|return"]
    await cal.control_activity(uid, "cancel", anchor, "both")
    assert [r["status"] for r in rows(cal)] == ["cancelled", "cancelled"]
    await cal.control_activity(uid, "restore", anchor, "return")
    assert [r["status"] for r in rows(cal)] == ["cancelled", "scheduled"]
    await cal.control_activity(uid, "cancel", anchor, "return")
    await cal.control_activity(uid, "restore", anchor, "outbound")
    assert [r["status"] for r in rows(cal)] == ["scheduled", "cancelled"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert [r["status"] for r in rows(cal)] == ["scheduled", "cancelled"]
    assert len(cal._events) == 1
    await cal.control_activity(uid, "restore", anchor, "both")
    assert [r["status"] for r in rows(cal)] == ["scheduled", "scheduled"]
    assert await hass.config_entries.async_unload(entry.entry_id)

async def test_one_off_keys_and_conflict(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    uid = await add_trip(cal, day, back="18:10")
    rows = [r for r in cal.management_departures() if r["uid"] == uid]
    assert len(rows) == 2
    departure = datetime.fromisoformat(rows[0]["departure"])
    later = datetime.fromisoformat(rows[1]["departure"])
    events = cal._calendar_events(departure-timedelta(hours=1), later+timedelta(hours=1))
    settings = {uid: cal._events[0]}
    now = later-timedelta(minutes=30)
    records = due_records(entry.entry_id, events, settings, now, now-timedelta(hours=1), {})
    assert [r["status"] for r in records] == ["simulated","skipped_conflict"]
    assert records[0]["key"] == uid+"|"+departure.isoformat()
    assert records[1]["key"] == uid+"|"+day.isoformat()+"|return"
    assert due_records(entry.entry_id, events, settings, now, now-timedelta(hours=1), {r["key"]:r for r in records}) == []
    await cal.control_activity(uid, "cancel", day.isoformat(), "outbound")
    assert [cal._occurrence_leg(o) for o in cal._calendar_events(departure-timedelta(hours=1),later+timedelta(hours=1))] == ["return"]
    await cal.control_activity(uid, "restore", day.isoformat(), "outbound")
    assert len(cal._calendar_events(departure-timedelta(hours=1),later+timedelta(hours=1))) == 2
    assert await hass.config_entries.async_unload(entry.entry_id)

async def test_invalid_return_is_rejected(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    with pytest.raises(HomeAssistantError):
        await add_trip(cal, day, back="17:00")
    assert not cal._events
    assert await hass.config_entries.async_unload(entry.entry_id)
