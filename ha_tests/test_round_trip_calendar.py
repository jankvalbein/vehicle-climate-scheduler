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

async def test_permanent_round_trip_deletion_keeps_journal_and_other_activity(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    uid = await add_trip(cal, day, True)
    other = await add_trip(cal, day+timedelta(days=4))
    rows = [r for r in cal.management_departures() if r["uid"] == uid]
    assert {r["leg"] for r in rows} == {"outbound", "return"}
    assert all(r["activity_summary"] == "Climbing" for r in rows)
    start = datetime.fromisoformat(rows[0]["departure"])-timedelta(minutes=30)
    events = cal._calendar_events(start, start+timedelta(hours=4))
    records = due_records(entry.entry_id, events, {e["uid"]:e for e in cal._events},
                          start, start-timedelta(hours=1), {})
    assert records and records[0]["activity_summary"] == "Climbing"
    assert records[0]["leg"] == "outbound"
    cal._journal = {r["key"]:r for r in records}
    await cal._save(cal._events)
    from copy import deepcopy
    history = deepcopy(cal._journal)
    with pytest.raises(HomeAssistantError):
        await cal.async_delete_event("foreign:uid")
    await cal.async_delete_event(uid)
    assert cal._journal == history
    assert {e["uid"] for e in cal._events} == {other}
    assert not any(r["uid"] == uid for r in cal.management_departures())
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert cal._journal == history
    assert {e["uid"] for e in cal._events} == {other}
    assert not any(o.uid == uid for o in cal._calendar_events(start, start+timedelta(days=5)))
    assert await hass.config_entries.async_unload(entry.entry_id)

async def test_native_calendar_uses_system_language_but_preserves_activity_base_name(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    uid = await add_trip(cal, day)
    hass.config.language = "de"
    rows = [r for r in cal.management_departures() if r["uid"] == uid]
    assert [r["summary"] for r in rows] == ["Climbing · Hinfahrt", "Climbing · Rückfahrt"]
    assert [r["activity_summary"] for r in rows] == ["Climbing", "Climbing"]
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_vacation_scopes_persistence_and_execution_filter(hass):
    entry, cal = await setup_calendar(hass)
    day = dt_util.utcnow().astimezone(cal._zone).date()+timedelta(days=3)
    next_day = day+timedelta(days=1)
    normal = await add_trip(cal, day, back="02:00", offset=1)
    period = await cal.save_vacation("", "Mountain", next_day.isoformat(), next_day.isoformat())
    await cal.save_departure("", "Holiday only", next_day.isoformat(), "08:00",
        [1,2,3,4,5,6,7], (next_day+timedelta(days=3)).isoformat(),
        23, 30, True, "include_all", [], vacation_scope="vacation_only", vacation_id=period)
    only = cal._events[-1]["uid"]
    await cal.save_departure("", "Always", next_day.isoformat(), "11:00",
        [], "", 23, 30, True, "include_all", [], vacation_scope="always")
    always = cal._events[-1]["uid"]
    await cal.save_departure("", "Normal one-off", next_day.isoformat(), "12:00",
        [], "", 23, 30, True, "include_all", [])
    single = cal._events[-1]["uid"]
    start = datetime.combine(day, datetime.min.time(), cal._zone)
    end = start+timedelta(days=5)
    def executed(calendar):
        return [(o.uid, calendar._occurrence_leg(o)) for o in calendar._calendar_events(start, end)]
    assert executed(cal) == [(normal, "outbound"), (only, "outbound"), (always, "outbound")]
    rows = cal.management_departures()
    assert any(r["uid"] == normal and r["leg"] == "return" and r["status"] == "vacation_suppressed" for r in rows)
    assert any(r["uid"] == single and r["status"] == "vacation_suppressed" for r in rows)
    return_start = datetime.combine(next_day, datetime.min.time(), cal._zone)+timedelta(hours=1, minutes=30)
    await cal._record_vacation_skips(return_start)
    await cal._record_vacation_skips(return_start)
    skips = [r for r in cal._journal.values() if r["status"] == "skipped_vacation"]
    assert len(skips) == 1 and skips[0]["leg"] == "return"
    assert not skips[0].get("live_run") and "command_steps" not in skips[0]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert cal.admin_snapshot()["vacations"][0]["vacation_id"] == period
    assert any(r["status"] == "skipped_vacation" for r in cal._journal.values())
    assert executed(cal) == [(normal, "outbound"), (only, "outbound"), (always, "outbound")]
    with pytest.raises(HomeAssistantError):
        await cal.save_vacation("foreign", "Foreign", day.isoformat(), next_day.isoformat())
    await cal.delete_vacation(period)
    assert executed(cal) == [(normal, "outbound"), (normal, "return"), (always, "outbound"), (single, "outbound")]
    assert next(e for e in cal._events if e["uid"] == only)["vacation_id"] == period
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    cal = entry.runtime_data["calendar"]
    assert not cal.admin_snapshot()["vacations"]
    assert (only, "outbound") not in executed(cal)
    assert await hass.config_entries.async_unload(entry.entry_id)
