from datetime import timedelta
from homeassistant.core import callback
from homeassistant.util import dt as dt_util
from homeassistant.helpers.storage import Store
from pytest_homeassistant.common import MockConfigEntry
from custom_components.vehicle_climate_scheduler.calendar import DepartureCalendar
from custom_components.vehicle_climate_scheduler.sensor import ProfileTimestamp, ProfileValue

DOMAIN = "vehicle_climate_scheduler"

async def make_calendar(hass, name):
    entry = MockConfigEntry(domain=DOMAIN, title=name, data={"name":name}, options={"mode":"simulation"})
    cal = DepartureCalendar(entry, Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures"), [], await dt_util.async_get_time_zone("Europe/Oslo"), [])
    cal.hass = hass
    entry.runtime_data = {"calendar":cal}
    cal._active = True
    return entry, cal

async def test_lifecycle_isolated_and_no_duplicate(hass):
    entry, cal = await make_calendar(hass, "A")
    other, other_cal = await make_calendar(hass, "B")
    now = dt_util.utcnow()
    key = entry.entry_id + ":one|" + now.isoformat()
    row = {"key":key, "live_run":True, "status":"dispatch_pending",
           "departure":(now+timedelta(minutes=15)).isoformat(),
           "planned_start":now.isoformat(), "recorded_at":now.isoformat(),
           "temperature":23, "minutes":15, "climate_binding":{"entity_id":"climate.private"},
           "error":"private provider error"}
    received = []
    @callback
    def receive(event):
        received.append(event.data)
    unsubscribe = hass.bus.async_listen(DOMAIN+"_lifecycle", receive)
    try:
        cal._journal[key] = row
        cal._publish_transitions()
        cal._publish_transitions()
        row["status"] = "live_running"
        row["start_confirmed_at"] = now.isoformat()
        cal._publish_transitions()
        row["status"] = "live_stop_pending"
        cal._publish_transitions()
        row["status"] = "stop_reported_off"
        cal._publish_transitions()
        other_cal._journal["simulation"] = {"status":"dispatch_pending"}
        other_cal._publish_transitions()
        await hass.async_block_till_done()
        assert [e["transition"] for e in received] == ["start_requested","start_confirmed","stop_requested","stop_confirmed"]
        assert all(e["vehicle_id"] == entry.entry_id and e["schema_version"] == 1 for e in received)
        assert all("climate_binding" not in e and "error" not in e for e in received)
        assert received[1]["start_confirmed_at"] == now.isoformat()
        assert received[0]["occurrence_id"] == key
        assert other.entry_id != entry.entry_id
    finally:
        unsubscribe()

async def test_timestamp_sensors_are_profile_specific(hass):
    entry, cal = await make_calendar(hass, "A")
    other, other_cal = await make_calendar(hass, "B")
    departure = dt_util.utcnow()+timedelta(hours=1)
    cal._events = [{"uid":entry.entry_id+":one","summary":"A",
                    "start":departure.isoformat(),
                    "end":(departure+timedelta(minutes=1)).isoformat(),"minutes":15}]
    assert ProfileTimestamp(entry,"next_departure","Next departure").native_value == departure
    assert ProfileTimestamp(entry,"next_climate_start","Next climate start").native_value == departure-timedelta(minutes=15)
    assert ProfileTimestamp(other,"next_departure","Next departure").native_value is None
    assert ProfileValue(entry,"operating_mode","Operating mode").native_value == "simulation"
    assert ProfileValue(entry,"session_status","Climate session status").native_value == "idle"
    cal._events = []
    assert ProfileTimestamp(entry,"next_departure","Next departure").native_value is None

async def test_planning_margin_and_rounding(hass):
    from datetime import datetime, timezone
    from homeassistant.exceptions import HomeAssistantError
    import pytest
    entry, cal = await make_calendar(hass, "A")
    now = datetime(2026,12,7,22,58,30,tzinfo=timezone.utc)
    defaults = cal.planning_defaults(15, now)
    departure = datetime.fromisoformat(defaults["departure"])
    assert defaults["start_date"] == "2026-12-08"
    assert defaults["departure_time"] == "00:15"
    assert departure-timedelta(minutes=15) >= now+timedelta(seconds=60)
    event = {"uid":entry.entry_id+":one","start":departure.isoformat(),"minutes":15}
    assert cal.validate_planning(event,now)["departure"] == departure.isoformat()
    with pytest.raises(HomeAssistantError, match="start_too_early"):
        cal.validate_planning(event, now+timedelta(minutes=1))

async def test_pruning_preserves_history_and_uncertainty(hass):
    entry, cal = await make_calendar(hass, "A")
    now = dt_util.utcnow()
    old = now-timedelta(days=7)
    def event(name, start, **extra):
        return {"uid":entry.entry_id+":"+name,"start":start.isoformat(),**extra}
    expired = event("expired",old)
    protected = event("protected",old)
    recurring = event("weekly",old,weekdays=[1])
    recent = event("recent",old+timedelta(seconds=1))
    cal._events = [expired,protected,recurring,recent]
    cal._journal = {expired["uid"]+"|x":{"status":"stop_reported_off"},
                    protected["uid"]+"|x":{"status":"live_stop_uncertain"}}
    original = dict(cal._journal)
    async def save(events):
        cal._events = events
    cal._save = save
    await cal._prune_expired_activities(now)
    assert cal._events == [protected,recurring,recent]
    assert cal._journal == original

async def test_manual_check_notification_is_localized_and_deduplicated(hass):
    from unittest.mock import patch
    entry, cal = await make_calendar(hass, "Test car")
    key = entry.entry_id + ":one|test"
    hass.config.language = "nb"
    cal._journal[key] = {"status":"live_stop_uncertain","live_run":True}
    with patch("homeassistant.components.persistent_notification.async_create") as notify:
        cal._publish_transitions()
        cal._publish_transitions()
        notify.assert_called_once()
        assert "Klimastopp kunne ikke bekreftes" in notify.call_args.args[1]
        assert "manuell kontroll" in notify.call_args.kwargs["title"]
        original_id = notify.call_args.kwargs["notification_id"]
        cal._journal[key]["status"] = "live_recovery_manual"
        cal._publish_transitions()
        assert notify.call_count == 2
        assert notify.call_args.kwargs["notification_id"] == original_id

async def test_notification_failure_does_not_interrupt_transition(hass):
    from unittest.mock import patch
    entry, cal = await make_calendar(hass, "Test car")
    key = entry.entry_id + ":one|test"
    cal._journal[key] = {"status":"dispatch_uncertain","live_run":True}
    with patch("homeassistant.components.persistent_notification.async_create", side_effect=RuntimeError("test")):
        cal._publish_transitions()
    assert cal._published_status[key] == "dispatch_uncertain"

async def test_missed_start_window_never_dispatches(hass):
    from unittest.mock import AsyncMock, patch
    entry, cal = await make_calendar(hass, "Missed")
    now = dt_util.utcnow()
    departure = now + timedelta(minutes=14)
    cal._events = [{"uid":entry.entry_id+":missed","summary":"Missed",
                    "start":departure.isoformat(),
                    "end":(departure+timedelta(minutes=1)).isoformat(),"minutes":15}]
    cal._live_armed_at = now-timedelta(hours=1)
    cal._live_configured = lambda: True
    cal._save = AsyncMock()
    with patch("custom_components.vehicle_climate_scheduler.dispatch.dispatch_climate", new_callable=AsyncMock) as dispatch:
        await cal._live_tick(now)
        await cal._live_tick(now+timedelta(seconds=15))
        dispatch.assert_not_awaited()
    assert len(cal._journal) == 1
    row = next(iter(cal._journal.values()))
    assert row["status"] == "live_skipped_window"
    assert row["error_code"] == "missed_start_window"
    cal._save.assert_awaited_once()

async def test_legacy_activity_order_and_edit_identity(hass):
    entry, cal = await make_calendar(hass, "Migration")
    now = dt_util.utcnow()
    departure = (now+timedelta(days=3)).replace(second=0,microsecond=0)
    old = {"uid":entry.entry_id+":old","summary":"Old","start":departure.isoformat(),
           "end":(departure+timedelta(minutes=1)).isoformat(),"minutes":15,"temperature":21}
    newer = dict(old,uid=entry.entry_id+":newer",summary="Newer")
    cal._events = [old,newer]
    assert [e["uid"] for e in cal.ordered_activities()] == [newer["uid"],old["uid"]]
    async def save(events):
        cal._events = events
    cal._save = save
    local = departure.astimezone(cal._zone)
    await cal.save_departure(old["uid"],"Edited",local.date().isoformat(),local.strftime("%H:%M"),
                             [],"",21,15,True,"skip_all",[])
    assert [e["uid"] for e in cal.ordered_activities()] == [newer["uid"],old["uid"]]
    assert cal._events[0]["summary"] == "Edited"
    assert cal._events[0].get("created_at") is None
