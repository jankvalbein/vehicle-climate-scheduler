"""Persistent departure calendar with bounded weekly recurrence; no actuators."""
from asyncio import Lock, CancelledError
from datetime import datetime, timedelta, date, time, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo

from homeassistant.components.calendar import CalendarEntity, CalendarEntityFeature, CalendarEvent
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.util import dt as dt_util
from .const import DOMAIN, profile_ready_signal
from .safety import SafetyControl, guard_permits
from .dispatch import PHYSICAL_PROVIDERS, physical_duration_valid, climate_reported_off, duration_limits, SCHEDULING_MARGIN_SECONDS
from homeassistant.helpers.event import async_track_time_interval
from .simulation import due_records, occurrence_display_metadata
from .localization import leg_label
from .recurrence import Profile, Schedule, VacationPeriod, next_departures, vacation_permits
from .holiday_calendars import load_calendar

ONE_OFF_RETENTION_DAYS = 7

WEEKDAYS = {"MO":1,"TU":2,"WE":3,"TH":4,"FR":5,"SA":6,"SU":7}

def parse_weekly(rule, start, zone):
    parts = rule.removeprefix("RRULE:").split(";")
    fields = dict(part.split("=", 1) for part in parts)
    if len(fields) != len(parts) or fields.pop("FREQ", None) != "WEEKLY" or fields.pop("INTERVAL", "1") != "1":
        raise ValueError("Only weekly recurrence with interval 1 is supported")
    days = fields.pop("BYDAY", None)
    weekdays = sorted({WEEKDAYS[d] for d in days.split(",")}) if days else [start.isoweekday()]
    until = fields.pop("UNTIL", None)
    end = None
    if until:
        if len(until) == 8:
            end = datetime.strptime(until, "%Y%m%d").date()
        elif until.endswith("Z"):
            end = datetime.strptime(until, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).astimezone(zone).date()
        else:
            end = datetime.strptime(until, "%Y%m%dT%H%M%S").date()
    if fields or (end and end < start.date()):
        raise ValueError("Unsupported recurrence or invalid end date")
    return weekdays, end.isoformat() if end else None

async def async_setup_entry(hass, entry, async_add_entities):
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures")
    data = await store.async_load()
    if data is not None and data.get("vehicle_id") != entry.entry_id:
        raise HomeAssistantError("Calendar ownership mismatch")
    holiday_calendar = await hass.async_add_executor_job(load_calendar, entry.options.get("country", "NO"))
    calendar = DepartureCalendar(entry, store, (data or {}).get("events", []), entry.options.get("timezone", hass.config.time_zone), (data or {}).get("ignored_holidays", []), (data or {}).get("vacations", []), holiday_calendar)
    # Preserve the original entry ID and calendar Store. Import legacy configuration once.
    legacy = data or {}
    if "climate_binding" not in entry.data:
        hass.config_entries.async_update_entry(entry, data={**entry.data, "climate_binding":legacy.get("climate_binding",{})})
    if any(key not in entry.options for key in ("temperature_limits", "mode", "timezone", "country")):
        hass.config_entries.async_update_entry(entry, options={
            "timezone":hass.config.time_zone,
            "country":"NO",
            "temperature_limits":legacy.get("temperature_limits",{"min":16,"max":30,"step":0.5}),
            "mode":"simulation" if legacy.get("simulation_armed_at") else "off",
            **entry.options,
        })
    calendar._temperature_limits = dict(entry.options["temperature_limits"])
    calendar._climate_binding = dict(entry.data["climate_binding"])
    calendar._safety_store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.safety")
    saved_safety = await calendar._safety_store.async_load()
    if (isinstance(saved_safety, dict) and saved_safety.get("binding") == calendar._climate_binding
            and calendar._climate_binding and saved_safety.get("inhibited") is False):
        calendar.safety.set_inhibited(False)
    calendar._default_temperature = entry.options.get("default_temperature")
    calendar._default_minutes = entry.options.get("default_minutes", 30)
    calendar._entry = entry
    calendar._script_entity = ""
    calendar._journal = legacy.get("simulation_journal", {})
    calendar._published_status = {key: row.get("status") for key, row in calendar._journal.items()}
    # A session cannot be safely attributed to VCS across reload/restart.
    for row in calendar._journal.values():
        if row.get("status") in ("live_start_pending", "live_running", "live_stop_pending") or (row.get("live_run") and row.get("status") == "dispatch_pending"):
            row["status"] = "live_recovery_manual"
            row["error"] = "Profile reloaded; session ownership uncertain. Check climate manually."
            calendar._recovery_dirty = True
    mode = entry.options["mode"]
    calendar._armed_at = (legacy.get("simulation_armed_at") or dt_util.utcnow().isoformat()) if mode == "simulation" else None
    # Adapter preview is explicitly configured, but only future start windows are eligible.
    if mode == "preview" and calendar._climate_binding:
        calendar._script_armed_at = dt_util.utcnow()

    entry.runtime_data["calendar"] = calendar
    async_add_entities([calendar])

class DepartureCalendar(CalendarEntity):
    _attr_has_entity_name = True
    _attr_name = "Departures"
    _attr_should_poll = False
    _attr_supported_features = CalendarEntityFeature.CREATE_EVENT | CalendarEntityFeature.DELETE_EVENT

    def __init__(self, entry, store, events, timezone_name, ignored_holidays, vacations=(), holiday_calendar=None):
        self._entry = entry
        self._holiday_calendar = holiday_calendar or load_calendar("NO")
        self._vehicle_id = entry.entry_id
        self._live_armed_at = None
        self._live_session = None
        self._met_task = None
        self._met_next_check = None
        self.safety = SafetyControl()
        self._safety_store = None
        self._safety_lock = Lock()
        self._recovery_dirty = False
        self._store = store
        self._events = events
        self._lock = Lock()
        self._temperature_limits = {"min":16,"max":30,"step":0.5}
        self._climate_binding = {}
        self._default_temperature = None
        self._default_minutes = 30
        self._script_entity = ""
        self._script_armed_at = None
        self._armed_at = None
        self._journal = {}
        self._published_status = {}
        self._active = False
        self._zone = ZoneInfo(timezone_name)
        self._profile = Profile(entry.entry_id, timezone_name, frozenset(ignored_holidays),
            tuple(VacationPeriod(v["vacation_id"], v["name"], date.fromisoformat(v["start_date"]),
                                 date.fromisoformat(v["end_date"])) for v in vacations))
        self._attr_unique_id = f"{entry.entry_id}_departures"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}, "name": entry.title, "manufacturer": "Vehicle Climate Scheduler"}

    def _schedule(self, event, include_suppressed=False):
        local = datetime.fromisoformat(event["start"]).astimezone(self._zone)
        def dates(field):
            return frozenset() if include_suppressed else frozenset(date.fromisoformat(d) for d in event.get(field, []))
        return Schedule(self._vehicle_id, event["uid"], local.date(), local.time(),
            temperature=event.get("temperature", 21.0), minutes=event.get("minutes", 30),
            holiday_policy=event.get("holiday_policy", "skip_all"),
            allowed_holidays=frozenset(event.get("allowed_holidays", [])),
            weekdays=frozenset(event["weekdays"]) if event.get("weekdays") else None,
            end_date=date.fromisoformat(event["end_date"]) if event.get("end_date") else None,
            cancelled_dates=dates("cancelled_dates"),
            paused_from=date.fromisoformat(event["paused_from"]) if event.get("paused_from") and not include_suppressed else None,
            paused_until=date.fromisoformat(event["paused_until"]) if event.get("paused_until") and not include_suppressed else None,
            return_time=time.fromisoformat(event["return_time"]) if event.get("return_time") else None,
            return_day_offset=event.get("return_day_offset", 0),
            cancelled_outbound_dates=dates("cancelled_outbound_dates"),
            cancelled_return_dates=dates("cancelled_return_dates"),
            vacation_scope=event.get("vacation_scope", "outside"), vacation_id=event.get("vacation_id"))

    def _vacation_permits(self, event, departure):
        return vacation_permits(self._profile, event.get("vacation_scope", "outside"),
                                event.get("vacation_id"), departure.astimezone(self._zone).date())

    def _vacation_snapshot(self, periods=None):
        return [{"vacation_id": v.vacation_id, "name": v.name, "start_date": v.start_date.isoformat(),
                 "end_date": v.end_date.isoformat()} for v in (self._profile.vacations if periods is None else periods)]

    async def save_vacation(self, vacation_id, name, start_date, end_date):
        """Create or edit a profile-local period without changing activity or session ownership."""
        try:
            if not isinstance(name, str) or not 1 <= len(name.strip()) <= 200:
                raise ValueError("Invalid vacation name")
            period = VacationPeriod(vacation_id or str(uuid4()), name.strip(),
                                    date.fromisoformat(start_date), date.fromisoformat(end_date))
        except (ValueError, TypeError) as exc:
            raise HomeAssistantError("invalid_vacation_period") from exc
        async with self._lock:
            if not self._active:
                raise HomeAssistantError("Vehicle not loaded")
            periods = self._profile.vacations
            if vacation_id and not any(v.vacation_id == vacation_id for v in periods):
                raise HomeAssistantError("unknown_vacation")
            updated = tuple(v for v in periods if v.vacation_id != vacation_id) + (period,)
            await self._save(self._events, vacations=updated)
            return period.vacation_id

    async def delete_vacation(self, vacation_id):
        """Retain activity references; vacation-only activities with missing periods stay inactive."""
        async with self._lock:
            if not self._active:
                raise HomeAssistantError("Vehicle not loaded")
            periods = tuple(v for v in self._profile.vacations if v.vacation_id != vacation_id)
            if len(periods) == len(self._profile.vacations):
                raise HomeAssistantError("unknown_vacation")
            await self._save(self._events, vacations=periods)

    def apply_vacation_options(self, event, vacation_scope=None, vacation_id=None):
        """Omitted fields preserve legacy/activity data; explicit scopes validate references."""
        if vacation_scope is None and vacation_id is None:
            return
        scope = event.get("vacation_scope", "outside") if vacation_scope is None else vacation_scope
        identity = event.get("vacation_id") if vacation_id is None else vacation_id or None
        if scope not in ("outside", "always", "vacation_only"):
            raise HomeAssistantError("invalid_vacation_scope")
        if scope == "vacation_only":
            if not identity or not any(v.vacation_id == identity for v in self._profile.vacations):
                raise HomeAssistantError("unknown_vacation")
            event["vacation_id"] = identity
        else:
            event.pop("vacation_id", None)
        event["vacation_scope"] = scope

    def _occurrence_leg(self, occurrence):
        return "return" if (occurrence.recurrence_id or "").endswith("|return") else "outbound"

    def _occurrence_anchor(self, occurrence):
        return (occurrence.recurrence_id or occurrence.start.astimezone(self._zone).date().isoformat()).split("|", 1)[0]

    def _calendar_events(self, start, end, include_suppressed=False, include_vacation_suppressed=False):
        result = []
        for e in self._events:
            if not include_suppressed and not e.get("enabled", True):
                continue
            if not e["uid"].startswith(self._vehicle_id + ":"):
                raise HomeAssistantError("Event ownership mismatch")
            original = datetime.fromisoformat(e["start"])
            if not e.get("weekdays") and not e.get("return_time"):
                finish = datetime.fromisoformat(e["end"])
                anchor = original.astimezone(self._zone).date().isoformat()
                if original < end and finish > start and (include_suppressed or (anchor not in e.get("cancelled_dates", []) and (include_vacation_suppressed or self._vacation_permits(e, original)))):
                    result.append(CalendarEvent(start=original, end=finish, summary=e["summary"], uid=e["uid"], description=e.get("description")))
                continue
            schedule = self._schedule(e, include_suppressed)
            lower = start - timedelta(minutes=1)
            days = max(1, (end.date() - lower.date()).days + 2)
            occurrences = next_departures(self._profile, (schedule,), lower, self._holiday_calendar.holidays, limit=2*(days+2), horizon_days=days,
                include_vacation_suppressed=include_suppressed or include_vacation_suppressed)
            for o in occurrences:
                if o.departure < end and o.departure + timedelta(minutes=1) > start:
                    identity = o.original_date.isoformat() if e.get("weekdays") else None
                    if o.leg == "return":
                        identity = o.original_date.isoformat() + "|return"
                    summary = e["summary"]
                    if e.get("return_time"):
                        label = leg_label(self.hass.config.language, o.leg)
                        summary = f"{summary} · {label}"
                    result.append(CalendarEvent(start=o.departure, end=o.departure+timedelta(minutes=1),
                        summary=summary, uid=e["uid"], recurrence_id=identity,
                        rrule=e.get("rrule") if o.leg == "outbound" else None, description=e.get("description")))
        return sorted(result, key=lambda e: e.start)

    @property
    def event(self):
        now = dt_util.utcnow()
        return next(iter(self._calendar_events(now, now+timedelta(days=366))), None)

    @property
    def extra_state_attributes(self):
        now = dt_util.utcnow()
        return {"vehicle_id": self._vehicle_id, "dispatch_enabled": bool(self._live_armed_at and self._live_configured()), "safety_inhibited": self.safety.inhibited, "start_permitted": self._start_permitted(), "next_departures": [{"summary": e.summary, "departure": e.start.isoformat()} for e in self._calendar_events(now, now+timedelta(days=366)) if e.start > now][:5]}

    async def async_get_events(self, hass, start_date, end_date):
        if end_date - start_date > timedelta(days=3660):
            raise HomeAssistantError("Calendar query too large")
        return self._calendar_events(start_date, end_date)

    def _publish_transitions(self):
        """Publish durable transitions, not historical rows or raw adapter data."""
        transitions = {
            "dispatch_pending": "start_requested",
            "live_running": "start_confirmed",
            "live_stop_pending": "stop_requested",
            "stop_reported_off": "stop_confirmed",
            "live_already_off": "already_off",
            "already_off": "already_off",
            "live_released": "ownership_relinquished",
            "live_recovery_manual": "recovery_required",
            "dispatch_uncertain": "uncertain",
            "live_stop_uncertain": "uncertain",
            "climate_returned": "uncertain",
            "live_skipped_guard": "skipped",
            "live_skipped_ambient": "skipped",
            "live_skipped_duration": "skipped",
            "live_skipped_window": "skipped",
            "skipped_conflict": "skipped",
        }
        for key, row in self._journal.items():
            status = row.get("status")
            if self._published_status.get(key) == status:
                continue
            self._published_status[key] = status
            # Simulation and preview must never emit physical lifecycle events.
            if not row.get("live_run") or status not in transitions:
                continue
            payload = {field: row[field] for field in (
                "summary", "planned_start", "departure", "temperature", "minutes",
                "start_confirmed_at", "stop_requested_at", "stop_confirmed_at",
                "recorded_at", "error_code", "ambient_reason", "ambient_source_reason",
                "ambient_source_mode", "ambient_celsius", "ambient_difference_celsius",
                "ambient_tolerance_celsius") if field in row}
            payload.update(schema_version=1, vehicle_id=self._vehicle_id,
                occurrence_id=key, mode="live", status=status,
                transition=transitions[status], published_at=dt_util.utcnow().isoformat())
            self.hass.bus.async_fire(DOMAIN + "_lifecycle", payload)
            if transitions[status] in ("uncertain", "ownership_relinquished", "recovery_required"):
                self._notify_manual_check(key, status)

    def _notify_manual_check(self, key, status):
        """Best-effort notification; never interfere with physical dispatch."""
        from hashlib import sha256
        from homeassistant.components import persistent_notification
        import logging
        try:
            notification_id = DOMAIN + "_" + sha256(key.encode()).hexdigest()[:24]
            norwegian = self.hass.config.language.split("-")[0] in ("nb", "nn", "no")
            if norwegian:
                title = "Vehicle Climate Scheduler: manuell kontroll nødvendig"
                reason = {
                    "dispatch_uncertain": "Klimastart kunne ikke bekreftes.",
                    "live_stop_uncertain": "Klimastopp kunne ikke bekreftes.",
                    "climate_returned": "Klimasesjonen kunne ikke bekreftes.",
                    "live_released": "Automatisk kontroll er frafalt.",
                    "live_recovery_manual": "Klimasesjonen er uavklart etter omstart.",
                }.get(status, "Klimasesjonen er uavklart.")
                message = (f"Bilprofil: {self._entry.title}\n\n{reason}\n\n"
                           "Kontroller klimatiseringen i bilen manuelt. "
                           "Dette forsøket gjentas ikke automatisk.")
            else:
                title = "Vehicle Climate Scheduler: manual check required"
                message = (f"Vehicle profile: {self._entry.title}\n\n"
                           "The climate session could not be safely confirmed or retained. "
                           "Check the vehicle climate manually. No automatic retry is made for this attempt.\n\n"
                           f"Status: {status}")
            persistent_notification.async_create(
                self.hass, message, title=title, notification_id=notification_id)
        except Exception:
            logging.getLogger(__name__).exception("Could not publish manual-check notification")


    async def _save(self, events, ignored=None, vacations=None):
        from dataclasses import replace
        ignored = self._profile.ignored_holidays if ignored is None else frozenset(ignored)
        profile = replace(self._profile, ignored_holidays=ignored, vacations=self._profile.vacations if vacations is None else vacations)
        await self._store.async_save({"vehicle_id": self._vehicle_id, "events": events, "ignored_holidays": sorted(ignored), "vacations": self._vacation_snapshot(profile.vacations), "simulation_armed_at": self._armed_at, "simulation_journal": self._journal, "temperature_limits": self._temperature_limits, "script_entity": self._script_entity, "climate_binding": self._climate_binding})
        self._profile = profile
        self._events = events
        self._publish_transitions()
        self.async_write_ha_state()
        self.async_update_event_listeners()

    async def async_create_event(self, **kwargs):
        start = kwargs.get("dtstart")
        if not isinstance(start, datetime) or start.utcoffset() is None:
            raise HomeAssistantError("Only timezone-aware departures are supported")
        summary = str(kwargs.get("summary", "")).strip()
        if not summary:
            raise HomeAssistantError("Departure title required")
        rule = kwargs.get("rrule")
        event = {"uid": f"{self._vehicle_id}:{uuid4()}", "temperature": self.default_temperature(), "summary": summary, "start": dt_util.as_utc(start).isoformat(), "end": (dt_util.as_utc(start)+timedelta(minutes=1)).isoformat(), "description": kwargs.get("description") or ""}
        if rule:
            try:
                weekdays, end = parse_weekly(rule, start.astimezone(self._zone), self._zone)
            except (ValueError, KeyError) as exc:
                raise HomeAssistantError("Only weekly recurrence with optional end date is supported; COUNT is not supported") from exc
            event.update(weekdays=weekdays, end_date=end, rrule=rule)
        async with self._lock:
            event["temperature"] = self.default_temperature()
            event["minutes"] = self._default_minutes
            event["created_at"] = dt_util.utcnow().isoformat()
            self.validate_planning(event)
            await self._save([*self._events, event])

    async def async_delete_event(self, uid, recurrence_id=None, recurrence_range=None):
        paired = next((e for e in self._events if e["uid"] == uid and e.get("return_time")), None)
        if paired and recurrence_id and not recurrence_range:
            day, _, suffix = recurrence_id.partition("|")
            if suffix not in ("", "return"):
                raise HomeAssistantError("Invalid recurrence identity")
            await self.control_activity(uid, "cancel", day, "return" if suffix else "outbound")
            return
        async with self._lock:
            event = next((e for e in self._events if e["uid"] == uid), None)
            if event is None or not uid.startswith(self._vehicle_id + ":") or recurrence_range:
                raise HomeAssistantError("Unknown or unsupported departure")
            if recurrence_id:
                if not event.get("weekdays"):
                    raise HomeAssistantError("Not a recurring departure")
                try:
                    day = date.fromisoformat(recurrence_id)
                except ValueError as exc:
                    raise HomeAssistantError("Invalid recurrence identity") from exc
                replacement = dict(event, cancelled_dates=sorted(set(event.get("cancelled_dates", [])) | {day.isoformat()}))
                await self._save([replacement if e["uid"] == uid else e for e in self._events])
            else:
                await self._save([e for e in self._events if e["uid"] != uid])

    def management_departures(self, now=None):
        """Upcoming display rows include exceptions, never used for execution."""
        now = now or dt_util.utcnow()
        settings = {e["uid"]: e for e in self._events}
        rows = []
        for occurrence in self._calendar_events(now, now+timedelta(days=366), include_suppressed=True):
            if occurrence.start <= now:
                continue
            event = settings[occurrence.uid]
            paired = bool(event.get("return_time"))
            leg = self._occurrence_leg(occurrence)
            day = self._occurrence_anchor(occurrence) if paired else occurrence.recurrence_id
            planned = occurrence.start-timedelta(minutes=event.get("minutes",30))
            key = occurrence.uid+"|"+(occurrence.recurrence_id or occurrence.start.isoformat())
            cancelled = day and (day in event.get("cancelled_dates", []) or day in event.get(f"cancelled_{leg}_dates", []))
            status = ("cancelled" if cancelled else
                      "disabled" if not event.get("enabled",True) else
                      "paused" if day and event.get("paused_from") and event.get("paused_until")
                      and event["paused_from"] <= day <= event["paused_until"] else
                      "vacation_suppressed" if not self._vacation_permits(event, occurrence.start) else "scheduled")
            row = {"uid":occurrence.uid,"recurrence_id":day,"summary":occurrence.summary,
                "departure":occurrence.start.isoformat(),"status":status,
                "editable":bool(day and planned > now and key not in self._journal)}
            if paired:
                row.update(occurrence_display_metadata(occurrence, event), occurrence_id=key)
            rows.append(row)
        # Include the first occurrence of every activity, even if a daily
        # series would otherwise fill the bounded expanded overview.
        # Keep independent bounded windows so suppressed rows never crowd
        # active departures out of the management view.
        active = [row for row in rows if row["status"] == "scheduled"]
        inactive = [row for row in rows if row["status"] != "scheduled"]
        visible = []
        for group in (active, inactive):
            first = {}
            for row in group:
                first.setdefault((row["uid"], row.get("leg")), row)
            selected = group[:30]
            for row in first.values():
                if row not in selected:
                    selected.append(row)
            visible.extend(selected)
        return sorted(visible,key=lambda r:r["departure"])

    async def control_activity(self, uid, action, day="", leg="both"):
        """Modify future scheduling only; never send a vehicle command."""
        async with self._lock:
            if not self._active or not uid.startswith(self._vehicle_id+":"):
                raise HomeAssistantError("Unknown departure")
            event = next((e for e in self._events if e["uid"] == uid),None)
            if event is None:
                raise HomeAssistantError("Unknown departure")
            now = dt_util.utcnow()
            today = now.astimezone(self._zone).date()
            updated = dict(event)
            if action not in ("cancel", "restore") and leg != "both":
                raise HomeAssistantError("Series actions apply to both legs")
            if action in ("cancel","restore"):
                try:
                    target = date.fromisoformat(day)
                except ValueError as exc:
                    raise HomeAssistantError("Invalid occurrence date") from exc
                paired = bool(event.get("return_time"))
                if leg not in ("both", "outbound", "return") or (not paired and leg != "both"):
                    raise HomeAssistantError("Invalid departure leg")
                lower = datetime.combine(target,datetime.min.time(),self._zone)
                upper = lower+timedelta(days=2 if paired else 1)
                occurrences = [o for o in self._calendar_events(lower,upper,include_suppressed=True)
                    if o.uid == uid and (self._occurrence_anchor(o) == target.isoformat() if paired else o.recurrence_id == target.isoformat())
                    and (leg == "both" or self._occurrence_leg(o) == leg)]
                if (not occurrences or (paired and leg == "both" and len(occurrences) != 2)
                        or any(o.start-timedelta(minutes=event.get("minutes",30)) <= now
                            or uid+"|"+(o.recurrence_id or o.start.isoformat()) in self._journal for o in occurrences)):
                    raise HomeAssistantError("occurrence_already_started_or_invalid")
                anchor = target.isoformat()
                dates = set(event.get("cancelled_dates", []))
                if not paired:
                    if action == "cancel":
                        dates.add(anchor)
                    else:
                        dates.discard(anchor)
                else:
                    outbound = set(event.get("cancelled_outbound_dates", []))
                    back = set(event.get("cancelled_return_dates", []))
                    if anchor in dates:
                        dates.discard(anchor)
                        outbound.add(anchor)
                        back.add(anchor)
                    selected = (outbound, back) if leg == "both" else (outbound,) if leg == "outbound" else (back,)
                    for cancelled in selected:
                        if action == "cancel":
                            cancelled.add(anchor)
                        else:
                            cancelled.discard(anchor)
                    updated["cancelled_outbound_dates"] = sorted(outbound)
                    updated["cancelled_return_dates"] = sorted(back)
                updated["cancelled_dates"] = sorted(dates)
            elif action == "pause":
                try:
                    until = date.fromisoformat(day)
                except ValueError as exc:
                    raise HomeAssistantError("Invalid pause date") from exc
                if not event.get("weekdays") or not today <= until <= today+timedelta(days=3660):
                    raise HomeAssistantError("Invalid pause interval")
                updated.update(paused_from=today.isoformat(),paused_until=until.isoformat())
            elif action == "resume":
                updated.pop("paused_from",None)
                updated.pop("paused_until",None)
            elif action in ("disable","enable"):
                updated["enabled"] = action == "enable"
                if action == "enable" and not event.get("weekdays"):
                    self.validate_planning(updated,now)
            else:
                raise HomeAssistantError("Unknown activity action")
            await self._save([updated if e["uid"] == uid else e for e in self._events])

    def planning_limits(self):
        return duration_limits(self._climate_binding, self._entry.options.get("mode", "off"))

    def planning_defaults(self, minutes=None, now=None):
        now = now or dt_util.utcnow()
        limits = self.planning_limits()
        minutes = self._default_minutes if minutes is None else minutes
        if not limits or type(minutes) is not int or not limits["min"] <= minutes <= limits["max"]:
            raise HomeAssistantError("invalid_planning_duration")
        earliest = now + timedelta(minutes=minutes, seconds=SCHEDULING_MARGIN_SECONDS)
        if earliest.second or earliest.microsecond:
            earliest = earliest.replace(second=0, microsecond=0) + timedelta(minutes=1)
        # The recurrence engine uses the first DST fold. Do not suggest a wall
        # time whose first fold is already too early during the autumn rollback.
        while True:
            local = earliest.astimezone(self._zone)
            first_fold = local.replace(fold=0).astimezone(timezone.utc)
            if first_fold >= earliest:
                break
            earliest += timedelta(minutes=1)
        return {"server_now": now.isoformat(), "departure": earliest.isoformat(),
                "start_date": local.date().isoformat(), "departure_time": local.strftime("%H:%M"),
                "planned_start": (earliest-timedelta(minutes=minutes)).isoformat(),
                "minutes": minutes, "margin_seconds": SCHEDULING_MARGIN_SECONDS}

    def validate_planning(self, event, now=None):
        """Validate enabled activities using the same recurrence engine as execution."""
        if not event.get("enabled", True):
            return None
        now = now or dt_util.utcnow()
        minutes = event.get("minutes", self._default_minutes)
        limits = self.planning_limits()
        if not limits or type(minutes) is not int or not limits["min"] <= minutes <= limits["max"]:
            raise HomeAssistantError("invalid_planning_duration")
        threshold = now + timedelta(seconds=SCHEDULING_MARGIN_SECONDS)
        departure = datetime.fromisoformat(event["start"])
        if event.get("return_time") and not event.get("weekdays"):
            schedule = self._schedule(event, include_suppressed=True)
            occurrences = next_departures(self._profile, (schedule,), departure-timedelta(days=1),
                self._holiday_calendar.holidays, limit=2, horizon_days=3, include_vacation_suppressed=True)
            if len(occurrences) != 2:
                raise HomeAssistantError("invalid_return_departure")
            if any(o.departure <= now for o in occurrences):
                raise HomeAssistantError("departure_in_past")
            if any(o.start < threshold for o in occurrences):
                raise HomeAssistantError("start_too_early")
            return {"departure": occurrences[0].departure.isoformat(), "planned_start": occurrences[0].start.isoformat(),
                    "return_departure": occurrences[1].departure.isoformat(), "return_planned_start": occurrences[1].start.isoformat(),
                    "vacation_suppressed": not self._vacation_permits(event, occurrences[0].departure),
                    "return_vacation_suppressed": not self._vacation_permits(event, occurrences[1].departure)}
        if not event.get("weekdays"):
            if departure <= now:
                raise HomeAssistantError("departure_in_past")
            planned_start = departure - timedelta(minutes=minutes)
            if planned_start < threshold:
                raise HomeAssistantError("start_too_early")
            return {"departure": departure.isoformat(), "planned_start": planned_start.isoformat(),
                    "vacation_suppressed": not self._vacation_permits(event, departure)}
        schedule = self._schedule(event)
        occurrences = next_departures(self._profile, (schedule,),
            threshold + timedelta(minutes=minutes) - timedelta(microseconds=1),
            self._holiday_calendar.holidays, limit=3 if schedule.return_time else 1)
        if not occurrences:
            raise HomeAssistantError("no_future_occurrence")
        first = occurrences[0]
        result = {"departure": first.departure.isoformat(), "planned_start": first.start.isoformat()}
        if schedule.return_time:
            result["first_leg"] = first.leg
            if first.leg == "outbound":
                back = next((o for o in occurrences if o.leg == "return" and o.original_date == first.original_date), None)
                if back:
                    result.update(return_departure=back.departure.isoformat(), return_planned_start=back.start.isoformat())
        return result

    def ordered_activities(self):
        # Legacy records have no creation timestamp. Preserve their relative
        # stored order as a deterministic fallback, newest insertion first.
        def sort_key(item):
            index, event = item
            return (event.get("created_at") or "", index)
        return [dict(event) for _, event in sorted(enumerate(self._events), key=sort_key, reverse=True)]

    async def _prune_expired_activities(self, now):
        """Called under the profile lock; never prune uncertain sessions."""
        terminal = {"simulated", "adapter_preview", "preview_failed",
            "stop_reported_off", "already_off", "live_already_off",
            "live_skipped_guard", "live_skipped_duration", "live_skipped_window", "live_skipped_ambient", "skipped_conflict",
            "skipped_before_arming", "skipped_expired", "skipped_vacation"}
        protected = {key.split("|", 1)[0] for key, row in self._journal.items()
                     if row.get("status") not in terminal}
        if self._live_session:
            protected.add(self._live_session["key"].split("|", 1)[0])
        cutoff = now - timedelta(days=ONE_OFF_RETENTION_DAYS)
        remaining = [event for event in self._events
                     if event.get("weekdays") or event.get("rrule")
                     or event["uid"] in protected
                     or datetime.fromisoformat(event["start"]) + timedelta(days=event.get("return_day_offset", 0) if event.get("return_time") else 0) > cutoff]
        if len(remaining) != len(self._events):
            await self._save(remaining)

    def admin_snapshot(self):
        return {"safety_inhibited": self.safety.inhibited, "start_permitted": self._start_permitted(), "ambient_mode": self._entry.options.get("ambient_mode", "off"), "duration_limits": self.planning_limits(), "scheduling_margin_seconds": SCHEDULING_MARGIN_SECONDS, "country": self._holiday_calendar.jurisdiction, "vacations": self._vacation_snapshot(), "default_temperature": self.default_temperature(), "default_minutes": self._default_minutes, "mode": "live" if self._live_armed_at and self._live_configured() else "preview" if self._script_armed_at else "simulation" if self._armed_at else "off", "temperature_limits": self._temperature_limits, "simulation_state": self.simulation_state(), "simulation_enabled": bool(self._armed_at), "simulation_log": sorted(self._journal.values(), key=lambda r:r["recorded_at"], reverse=True)[:20], "timezone": self._profile.timezone_name, "vehicle_id": self._vehicle_id, "events": self.ordered_activities(), "ignored_holidays": sorted(self._profile.ignored_holidays), "next_departures": self.extra_state_attributes["next_departures"], "management_departures": self.management_departures()}

    def holiday_snapshot(self, year):
        return {"holidays": list(self._holiday_calendar.rows(year)),
                "holiday_choices": self._holiday_calendar.catalog(),
                "holiday_year_available": self._holiday_calendar.available(year),
                "holiday_first_year": self._holiday_calendar.first_year,
                "holiday_last_year": self._holiday_calendar.last_year}

    def _merge_holiday_exceptions(self, previous, selected):
        # Inactive jurisdictions' selections remain dormant, so changing
        # country and later changing back does not destroy stored rules.
        return sorted((set(previous) - self._holiday_calendar.ids) | set(selected))

    async def set_holiday(self, holiday_id, active):
        if holiday_id not in self._holiday_calendar.ids:
            raise HomeAssistantError("Unknown holiday")
        async with self._lock:
            ignored = set(self._profile.ignored_holidays)
            if active:
                ignored.discard(holiday_id)
            else:
                ignored.add(holiday_id)
            await self._save(self._events, ignored)

    async def update_settings(self, uid, temperature, minutes, enabled, holiday_policy, allowed_holidays):
        from math import isfinite
        if not isfinite(temperature) or not self.valid_temperature(temperature) or not 1 <= minutes <= 120:
            raise HomeAssistantError("Invalid temperature or duration")
        if holiday_policy not in ("skip_all", "include_all", "skip_except_selected"):
            raise HomeAssistantError("Invalid holiday policy")
        if not set(allowed_holidays) <= self._holiday_calendar.ids:
            raise HomeAssistantError("Unknown holiday")
        async with self._lock:
            if not self.valid_temperature(temperature):
                raise HomeAssistantError("Temperature no longer fits profile limits")
            if not uid.startswith(self._vehicle_id + ":") or not any(e["uid"] == uid for e in self._events):
                raise HomeAssistantError("Unknown departure")
            updated = [dict(e, temperature=temperature, minutes=minutes, enabled=enabled, holiday_policy=holiday_policy, allowed_holidays=self._merge_holiday_exceptions(e.get("allowed_holidays", []), allowed_holidays)) if e["uid"] == uid else e for e in self._events]
            self.validate_planning(next(e for e in updated if e["uid"] == uid))
            await self._save(updated)

    def apply_return_options(self, event, return_time=None, return_day_offset=None):
        """Missing fields preserve existing data; explicit empty clock removes return."""
        if return_time is None and return_day_offset is None:
            return
        if return_time == "":
            if return_day_offset not in (None, 0):
                raise HomeAssistantError("Invalid return day offset")
            if event.get("return_time"):
                outbound = set(event.pop("cancelled_outbound_dates", [])) | set(event.get("cancelled_dates", []))
                if event.get("weekdays"):
                    if outbound:
                        event["cancelled_dates"] = sorted(outbound)
                elif datetime.fromisoformat(event["start"]).astimezone(self._zone).date().isoformat() in outbound:
                    event["enabled"] = False
                    event.pop("cancelled_dates", None)
            event.pop("cancelled_return_dates", None)
            event.pop("return_time", None)
            event.pop("return_day_offset", None)
            return
        if return_time is not None:
            try:
                clock = time.fromisoformat(return_time)
                if clock.tzinfo is not None:
                    raise ValueError("Return time must be local")
            except (ValueError, TypeError) as exc:
                raise HomeAssistantError("Invalid return time") from exc
            event["return_time"] = clock.isoformat()
        if return_day_offset is not None:
            if type(return_day_offset) is not int or return_day_offset not in (0, 1):
                raise HomeAssistantError("Invalid return day offset")
            event["return_day_offset"] = return_day_offset
        try:
            self._schedule(event)
        except (ValueError, TypeError, OverflowError) as exc:
            raise HomeAssistantError(str(exc)) from exc

    async def save_departure(self, uid, summary, start_date, departure_time, weekdays, end_date, temperature, minutes, enabled, holiday_policy, allowed_holidays, ambient_override=None, return_time=None, return_day_offset=None, vacation_scope=None, vacation_id=None):
        if ambient_override is not None and type(ambient_override) is not bool:
            raise HomeAssistantError("Invalid temperature override")
        from math import isfinite
        from datetime import time
        try:
            day = date.fromisoformat(start_date)
            clock = time.fromisoformat(departure_time)
            end = date.fromisoformat(end_date) if end_date else None
            local = datetime.combine(day, clock, self._zone)
            start = local.astimezone(timezone.utc)
            if clock.tzinfo is not None or start.astimezone(self._zone).replace(tzinfo=None) != local.replace(tzinfo=None):
                raise ValueError("Invalid local departure time")
            if len(summary) > 200 or not isfinite(temperature) or not self.valid_temperature(temperature) or not 1 <= minutes <= 120:
                raise ValueError("Invalid departure settings")
            if not set(allowed_holidays) <= self._holiday_calendar.ids:
                raise ValueError("Unknown holiday")
            if not weekdays and end is not None:
                raise ValueError("End date applies only to recurring departures")
            Schedule(self._vehicle_id, uid or "new", day, clock, temperature=temperature, minutes=minutes, weekdays=frozenset(weekdays) if weekdays else None, end_date=end, holiday_policy=holiday_policy)
        except (ValueError, TypeError, OverflowError) as exc:
            raise HomeAssistantError(str(exc)) from exc
        async with self._lock:
            if not self.valid_temperature(temperature):
                raise HomeAssistantError("Temperature no longer fits profile limits")
            previous = next((e for e in self._events if e["uid"] == uid), None) if uid else None
            if uid and (previous is None or not uid.startswith(self._vehicle_id + ":")):
                raise HomeAssistantError("Unknown departure")
            identity = uid or f"{self._vehicle_id}:{uuid4()}"
            event = dict(previous or {}, ambient_override=(previous or {}).get("ambient_override", False) if ambient_override is None else ambient_override, uid=identity, summary=summary.strip() or "Planned departure", start=start.isoformat(), end=(start+timedelta(minutes=1)).isoformat(), weekdays=sorted(set(weekdays)), end_date=end_date or None, temperature=temperature, minutes=minutes, enabled=enabled, holiday_policy=holiday_policy, allowed_holidays=self._merge_holiday_exceptions((previous or {}).get("allowed_holidays", []), allowed_holidays))
            self.apply_return_options(event, return_time, return_day_offset)
            self.apply_vacation_options(event, vacation_scope, vacation_id)
            try:
                self._schedule(event)
            except (ValueError, TypeError, OverflowError) as exc:
                raise HomeAssistantError(str(exc)) from exc
            if previous is None:
                event["created_at"] = dt_util.utcnow().isoformat()
            if weekdays:
                reverse = {v:k for k,v in WEEKDAYS.items()}
                event["rrule"] = "FREQ=WEEKLY;BYDAY=" + ",".join(reverse[v] for v in event["weekdays"]) + (";UNTIL=" + end.strftime("%Y%m%d") if end else "")
            else:
                event.pop("rrule", None)
                event.pop("paused_from", None)
                event.pop("paused_until", None)
            if previous and (previous["start"] != event["start"] or previous.get("weekdays", []) != event["weekdays"]):
                for field in ("cancelled_dates", "cancelled_outbound_dates", "cancelled_return_dates"):
                    if field in event or field == "cancelled_dates":
                        event[field] = []
            self.validate_planning(event)
            await self._save([event if e["uid"] == identity else e for e in self._events] if previous else [*self._events, event])

    async def set_safety_inhibited(self, inhibited):
        """Persist user permission separately from the session journal."""
        async with self._safety_lock:
            if not self._active or self._safety_store is None:
                raise HomeAssistantError("Vehicle profile unavailable")
            if inhibited:
                self.safety.set_inhibited(True)
            elif not self._live_configured():
                raise HomeAssistantError("Native physical safety control is not configured")
            try:
                await self._safety_store.async_save({
                    "binding": dict(self._climate_binding), "inhibited": inhibited})
            except Exception:
                self.safety.set_inhibited(True)
                raise
            if not inhibited and self.safety.inhibited:
                self.safety.set_inhibited(False)
                self._live_armed_at = dt_util.utcnow()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self._active = True
        if self._live_configured():
            self._live_armed_at = dt_util.utcnow()
        if self._recovery_dirty:
            await self._save(self._events)
        self.async_on_remove(async_track_time_interval(self.hass, self._tick, timedelta(seconds=15)))
        # Platforms can finish in either order, especially after asynchronous
        # holiday loading. Refresh entities that were added before the calendar.
        async_dispatcher_send(self.hass, profile_ready_signal(self._vehicle_id))

    async def async_will_remove_from_hass(self):
        self._active = False
        if self._met_task is not None:
            self._met_task.cancel()
            try:
                await self._met_task
            except CancelledError:
                pass
        async with self._lock:
            await super().async_will_remove_from_hass()

    async def set_simulation(self, enabled):
        async with self._lock:
            if not self._active:
                raise HomeAssistantError("Profile unloaded")
            if enabled and self._script_armed_at:
                raise HomeAssistantError("Disable script mode first")
            previous = self._armed_at
            self._armed_at = (previous or dt_util.utcnow().isoformat()) if enabled else None
            try:
                await self._save(self._events)
            except Exception:
                self._armed_at = previous
                raise

    def _schedule_met_prefetch(self, now):
        """Refresh weather outside the scheduler lock, for imminent starts only."""
        from .met_runtime import authorized, prefetch
        from .location import read_location
        from .met_forecast import location_key
        if self._met_task is not None and not self._met_task.done():
            return
        if not self._live_armed_at or self._live_session or not self._start_permitted():
            return
        options = self._entry.options
        binding = dict(self._climate_binding)
        if not authorized(options, binding):
            return
        if self._met_next_check and now < self._met_next_check:
            return
        settings = {e["uid"]: e for e in self._events}
        for event in self._calendar_events(now, now+timedelta(hours=2, minutes=1)):
            config = settings[event.uid]
            minutes = config.get("minutes", 30)
            start = event.start - timedelta(minutes=minutes)
            key = event.uid + "|" + (event.recurrence_id or event.start.isoformat())
            if (key in self._journal or config.get("ambient_override") is True
                    or not physical_duration_valid(binding, minutes)
                    or start < self._live_armed_at
                    or not now+timedelta(seconds=15) <= start <= now+timedelta(minutes=10)):
                continue
            location = read_location(self.hass, binding, now)
            if not location.valid:
                continue
            rounded = location_key(location.latitude, location.longitude)
            generation = self.safety.generation
            def permitted():
                current = dt_util.utcnow()
                if (not self._active or not self._start_permitted()
                        or not self.safety.permits(generation)
                        or not authorized(self._entry.options, binding)
                        or self._climate_binding != binding or current >= start):
                    return False
                current_location = read_location(self.hass, binding, current)
                return (current_location.valid and
                    location_key(current_location.latitude, current_location.longitude) == rounded
                    and any(e == config for e in self._events))
            async def refresh():
                try:
                    await prefetch(self.hass, binding, options, dt_util.utcnow(), permitted)
                except Exception:
                    # No URL, coordinates or external exception text in the log.
                    import logging
                    logging.getLogger(__name__).warning("Weather cache refresh unavailable")
            self._met_next_check = now+timedelta(minutes=1)
            self._met_task = self.hass.async_create_task(refresh(), "VCS weather prefetch")
            return

    async def _record_vacation_skips(self, now):
        """Record normal activities withheld during vacation, never invent an actuator attempt."""
        armed = self._live_armed_at or self._script_armed_at
        if armed is None and self._armed_at:
            armed = datetime.fromisoformat(self._armed_at)
        if armed is None or armed > now or not self._profile.vacations:
            return
        settings = {e["uid"]: e for e in self._events}
        records = {}
        for event in self._calendar_events(now, now+timedelta(hours=2, minutes=1),
                                           include_vacation_suppressed=True):
            config = settings[event.uid]
            if config.get("vacation_scope", "outside") != "outside" or self._vacation_permits(config, event.start):
                continue
            minutes = config.get("minutes", 30)
            start = event.start-timedelta(minutes=minutes)
            key = event.uid+"|"+(event.recurrence_id or event.start.isoformat())
            if key in self._journal or start < armed or not start <= now < event.start:
                continue
            records[key] = {"key":key, "vehicle_id":self._vehicle_id, "summary":event.summary,
                "departure":event.start.isoformat(), "planned_start":start.isoformat(),
                "recorded_at":now.isoformat(), "temperature":config.get("temperature",21),
                "minutes":minutes, "status":"skipped_vacation",
                **occurrence_display_metadata(event, config)}
        if records:
            previous = self._journal
            self._journal = dict(previous, **records)
            try:
                await self._save(self._events)
            except Exception:
                self._journal = previous
                raise

    async def _tick(self, _now):
        async with self._lock:
            if not self._active:
                return
            now = dt_util.utcnow()
            await self._prune_expired_activities(now)
            if self._live_armed_at or self._live_session:
                await self._live_tick(now)
            elif self._script_armed_at:
                await self._dispatch_tick(now)
            elif self._armed_at:
                records = due_records(self._vehicle_id, self._calendar_events(now, now+timedelta(hours=2, minutes=1)), {e["uid"]:e for e in self._events}, now, datetime.fromisoformat(self._armed_at), self._journal)
                if records:
                    previous = self._journal
                    self._journal = dict(previous, **{r["key"]:r for r in records})
                    try:
                        await self._save(self._events)
                    except Exception:
                        self._journal = previous
                        raise
            await self._record_vacation_skips(dt_util.utcnow())
            self.async_write_ha_state()
            self._schedule_met_prefetch(dt_util.utcnow())

    def simulation_state(self):
        now = dt_util.utcnow()
        if not self._armed_at:
            return {"status": "disabled"}
        events = self._calendar_events(now, now + timedelta(days=366))
        settings = {e["uid"]: e for e in self._events}
        active = []
        pending = []
        for event in events:
            if event.start <= now or not event.uid.startswith(self._vehicle_id + ":"):
                continue
            config = settings[event.uid]
            start = event.start - timedelta(minutes=config.get("minutes", 30))
            key = event.uid + "|" + (event.recurrence_id or event.start.isoformat())
            info = {"summary": event.summary, "departure": event.start.isoformat(), "planned_start": start.isoformat(), "temperature": config.get("temperature", 21.0), "minutes": config.get("minutes", 30), **occurrence_display_metadata(event, config)}
            if key in self._journal and self._journal[key]["status"] == "simulated" and start <= now:
                row = self._journal[key]
                active.append(dict(info, temperature=row["temperature"], recorded_at=row["recorded_at"], status="running", remaining_minutes=max(0, int((event.start-now).total_seconds()+59)//60)))
            elif key not in self._journal:
                pending.append(dict(info, status="waiting"))
        if active:
            return active[0]
        if pending:
            return min(pending, key=lambda item: item["planned_start"])
        if self._journal:
            return {"status": "completed"}
        return {"status": "idle"}

    def valid_temperature(self, temperature):
        from math import isfinite, isclose
        limits = self._temperature_limits
        if not isfinite(temperature) or not limits["min"] <= temperature <= limits["max"]:
            return False
        steps = (temperature-limits["min"])/limits["step"]
        return isclose(steps, round(steps), abs_tol=1e-7)

    async def set_temperature_limits(self, minimum, maximum, step):
        from math import isfinite, isclose
        if not all(isfinite(x) for x in (minimum, maximum, step)) or not 5 <= minimum <= maximum <= 40 or not 0.1 <= step <= 5:
            raise HomeAssistantError("Invalid temperature limits")
        if not isclose((maximum-minimum)/step, round((maximum-minimum)/step), abs_tol=1e-7):
            raise HomeAssistantError("Maximum must align with temperature step")
        async with self._lock:
            old = self._temperature_limits
            self._temperature_limits = {"min":minimum,"max":maximum,"step":step}
            try:
                if any(not self.valid_temperature(e.get("temperature",21)) for e in self._events):
                    raise HomeAssistantError("Existing activities have temperatures outside the new limits or step. Edit those activities first.")
                await self._save(self._events)
            except Exception:
                self._temperature_limits = old
                raise

    def default_temperature(self):
        if self._default_temperature is not None:
            return self._default_temperature
        limits = self._temperature_limits
        steps = min(round((limits["max"]-limits["min"])/limits["step"]), max(0, round((21-limits["min"])/limits["step"])))
        return round(limits["min"]+steps*limits["step"], 8)

    async def configure_script(self, entity_id):
        from .dispatch import validate_binding
        async with self._lock:
            if self._script_armed_at:
                raise HomeAssistantError("Disable script mode before changing binding")
            if entity_id and self._climate_binding:
                raise HomeAssistantError("Remove climate binding first")
            if entity_id:
                validate_binding(self.hass, self._vehicle_id, entity_id)
            previous = self._script_entity
            self._script_entity = entity_id
            try:
                await self._save(self._events)
            except Exception:
                self._script_entity = previous
                raise

    async def set_script_mode(self, enabled):
        from .dispatch import validate_binding
        async with self._lock:
            if not self._active:
                raise HomeAssistantError("Profile unloaded")
            if enabled:
                if self._armed_at:
                    raise HomeAssistantError("Disable simulation first")
                if self._climate_binding:
                    from .dispatch import validate_climate
                    validate_climate(self.hass, self._vehicle_id, self._climate_binding)
                else:
                    raise HomeAssistantError("Select a climate entity for adapter validation")
                self._script_armed_at = self._script_armed_at or dt_util.utcnow()
            else:
                self._script_armed_at = None

    def _live_configured(self):
        options = self._entry.options
        return (self._active and options.get("mode") == "live"
                and self._climate_binding.get("provider") in PHYSICAL_PROVIDERS
                and self._entry.data.get("climate_binding") == self._climate_binding
                and options.get("live_binding") == self._climate_binding
                and (options.get("native_safety") is True or bool(options.get("live_guard"))))

    def _live_permitted(self):
        """Common fail-closed authorization; not proof of vehicle inactivity."""
        if not self._live_configured():
            return False
        options = self._entry.options
        if options.get("native_safety") is True:
            return self.safety.permits() and guard_permits(self.hass, options.get("live_guard", ""))
        return bool(options.get("live_guard")) and guard_permits(self.hass, options["live_guard"])

    def _start_permitted(self):
        """Start policy; currently requires the common safety guard."""
        return self._live_permitted()

    def _session_continuous(self, row):
        """Observed continuity is necessary, but does not prove ownership."""
        from .dispatch import climate_session_marker
        binding = row.get("climate_binding", {})
        if binding != self._climate_binding or not row.get("session_marker"):
            return False
        state = self.hass.states.get(binding["entity_id"])
        return climate_session_marker(state, row["temperature"], binding, self.hass) == row["session_marker"]

    def _stop_permitted(self, row):
        """Never stop without authorization and the retained observed session."""
        return (self._live_permitted()
                and self._journal.get(row["key"]) is row
                and row.get("climate_binding") == self._climate_binding
                and row.get("status") in ("live_running", "live_stop_pending")
                and bool(row.get("session_marker"))
                and (self._entry.options.get("native_safety") is not True
                     or self.safety.permits(row.get("safety_generation", -1))))

    async def _live_tick(self, now):
        from .dispatch import climate_session_marker, dispatch_climate, stop_climate
        from .config_flow import migrate_legacy_bindings
        if self._live_session is not None:
            row = self._live_session
            state = self.hass.states.get(row["climate_binding"]["entity_id"])
            if not self._live_permitted():
                row["status"] = "live_released"
                row["error"] = "Safety guard or authorization changed; manual control retained"
            elif climate_reported_off(state, row["climate_binding"]):
                row["status"] = "live_already_off"
            elif not self._session_continuous(row):
                row["status"] = "live_released"
                row["error"] = "Climate continuity changed; manual control retained"
            elif not self._stop_permitted(row):
                row["status"] = "live_released"
                row["error"] = "Safety guard or authorization changed; manual control retained"
            elif now < datetime.fromisoformat(row["departure"]):
                return
            elif now - datetime.fromisoformat(row["departure"]) > timedelta(seconds=30):
                row["status"] = "live_released"
                row["error"] = "Stop window missed; manual control retained"
            else:
                row["status"] = "live_stop_pending"
                # Persist before any stop command; no automatic retry on failure.
                self._live_session = None
                await self._save(self._events)
                try:
                    row["status"] = await stop_climate(self.hass, self._climate_binding, row, lambda: self._stop_permitted(row))
                    row["stopped_at"] = dt_util.utcnow().isoformat()
                    row["reported_state"] = "off"
                except Exception as exc:
                    row["status"] = "live_stop_uncertain"
                    row["error"] = f"{type(exc).__name__}: {exc}"
                await self._save(self._events)
                return
            self._live_session = None
            await self._save(self._events)
            return
        if not self._live_configured() or not self._live_armed_at:
            return
        # Only future windows after explicit profile activation/reload, no catch-up.
        events = self._calendar_events(now, now + timedelta(hours=2, minutes=1))
        settings = {e["uid"]: e for e in self._events}
        for event in events:
            config = settings[event.uid]
            minutes = config.get("minutes", 30)
            start = event.start - timedelta(minutes=minutes)
            key = event.uid + "|" + (event.recurrence_id or event.start.isoformat())
            if key in self._journal or start < self._live_armed_at or not start <= now < event.start:
                continue
            row = {"key": key, "vehicle_id": self._vehicle_id, "summary": event.summary,
                   "departure": event.start.isoformat(), "planned_start": start.isoformat(),
                   "recorded_at": now.isoformat(), "temperature": config.get("temperature", 21),
                   "minutes": minutes, "climate_binding": dict(self._climate_binding),
                   "live_run": True, "status": "dispatch_pending", **occurrence_display_metadata(event, config)}
            if now - start > timedelta(seconds=30):
                row["status"] = "live_skipped_window"
                row["error_code"] = "missed_start_window"
                self._journal[key] = row
                try:
                    await self._save(self._events)
                except Exception:
                    self._journal.pop(key, None)
                    raise
                continue
            if not self._start_permitted() or not physical_duration_valid(self._climate_binding, minutes):
                row["status"] = "live_skipped_guard" if not self._start_permitted() else "live_skipped_duration"
                row["error_code"] = row["status"]
                self._journal[key] = row
                await self._save(self._events)
                continue
            if any(r.get("status") in ("dispatch_pending", "dispatch_uncertain", "live_start_pending", "live_running", "live_stop_pending", "live_stop_uncertain", "live_recovery_manual", "climate_reported_active", "climate_returned")
                   and datetime.fromisoformat(r["departure"]) > now for r in self._journal.values()):
                row["status"] = "skipped_conflict"
                self._journal[key] = row
                await self._save(self._events)
                continue
            from .ambient_resolver import evaluate_profile
            decision, observation = evaluate_profile(self.hass, self._climate_binding,
                self._entry.options, config, now)
            row["ambient_reason"] = decision.reason
            if observation is not None:
                row["ambient_source_reason"] = observation.reason
                row["ambient_source_mode"] = self._entry.options.get("ambient_mode")
            if decision.ambient_celsius is not None:
                row["ambient_celsius"] = decision.ambient_celsius
                row["ambient_difference_celsius"] = decision.difference_celsius
                if decision.difference_celsius is not None:
                    row["ambient_tolerance_celsius"] = float(self._entry.options.get("ambient_tolerance", 10))
            if not decision.permitted:
                row["status"] = "live_skipped_ambient"
                row["error_code"] = decision.reason
                self._journal[key] = row
                try:
                    await self._save(self._events)
                except Exception:
                    self._journal.pop(key, None)
                    raise
                continue
            if self._entry.options.get("native_safety") is True:
                row["safety_generation"] = self.safety.generation
            self._journal[key] = row
            try:
                await self._save(self._events)
            except Exception:
                self._journal.pop(key, None)
                raise
            def permitted():
                return (self._start_permitted() and self._journal.get(key) is row
                        and dt_util.utcnow() < event.start
                        and (self._entry.options.get("native_safety") is not True
                             or self.safety.permits(row.get("safety_generation", -1))))
            try:
                await migrate_legacy_bindings(self.hass)
                row.update(await dispatch_climate(self.hass, self._climate_binding, row, self._temperature_limits, permitted))
                state = self.hass.states.get(self._climate_binding["entity_id"])
                marker = climate_session_marker(state, row["temperature"], row["climate_binding"], self.hass)
                if not marker or not permitted():
                    row["status"] = "climate_returned"
                    row["error"] = "Start returned but session continuity not confirmed; manual check required"
                else:
                    row["session_marker"] = marker
                    row["status"] = "live_running"
                    await self._save(self._events)
                    self._live_session = row
            except Exception as exc:
                row["status"] = "dispatch_uncertain"
                row["error"] = f"{type(exc).__name__}: {exc}"
            await self._save(self._events)
            # At most one physical attempt per scheduler tick.
            return

    async def _dispatch_tick(self, now):
        from .dispatch import validate_binding, dispatch_once
        if not self._active or not self._script_armed_at:
            return
        events = self._calendar_events(now, now+timedelta(hours=2, minutes=1))
        settings = {e["uid"]:e for e in self._events}
        records = due_records(self._vehicle_id, events, settings, now, self._script_armed_at, self._journal)
        for row in records:
            # A real script is never started for a window that began before explicit arming.
            if datetime.fromisoformat(row["planned_start"]) < self._script_armed_at:
                row["status"] = "skipped_before_arming"
            elif row["status"] == "simulated":
                row["status"] = "dispatch_pending"
                row["script_entity"] = self._script_entity
                row["climate_binding"] = dict(self._climate_binding)
        if not records:
            return
        previous = self._journal
        self._journal = dict(previous, **{r["key"]:r for r in records})
        try:
            await self._save(self._events)
        except Exception:
            self._journal = previous
            raise
        for row in records:
            if row["status"] != "dispatch_pending":
                continue
            try:
                if not self._active or dt_util.utcnow() >= datetime.fromisoformat(row["departure"]):
                    row["status"] = "skipped_expired"
                else:
                    if self._climate_binding:
                        from .dispatch import preview_climate
                        row["action_plan"] = preview_climate(self.hass, self._climate_binding, row, self._temperature_limits)
                        row["status"] = "adapter_preview"
                    else:
                        raise HomeAssistantError("Script execution is locked in this pilot")
            except Exception as exc:
                row["status"] = "preview_failed"
                row["error"] = str(exc)
            await self._save(self._events)

    async def configure_climate(self, entity_id, confirmed):
        from .dispatch import climate_candidates, validate_climate
        async with self._lock:
            if self._script_armed_at:
                raise HomeAssistantError("Disable dispatch before changing binding")
            if entity_id and self._script_entity:
                raise HomeAssistantError("Remove script binding first")
            binding = {}
            if entity_id:
                candidate = next((c for c in climate_candidates(self.hass) if c["entity_id"] == entity_id), None)
                if candidate is None or not confirmed:
                    raise HomeAssistantError("Explicit vehicle verification required")
                binding = {k:candidate[k] for k in ("entity_id","device_id","provider")}
                binding["generic_confirmed"] = confirmed
                validate_climate(self.hass,self._vehicle_id,binding)
            old = self._climate_binding
            self._climate_binding = binding
            try:
                await self._save(self._events)
            except Exception:
                self._climate_binding = old
                raise

    async def set_mode(self, mode, confirmed):
        from .dispatch import validate_climate
        async with self._lock:
            if not self._active:
                raise HomeAssistantError("Profile unloaded")
            if mode not in ("off", "simulation", "preview"):
                raise HomeAssistantError("Physical dispatch is not available in this pilot")
            if mode == "preview":
                if not confirmed or not self._climate_binding:
                    raise HomeAssistantError("Confirm the connected vehicle first")
                validate_climate(self.hass, self._vehicle_id, self._climate_binding)
            previous = self._armed_at, self._script_armed_at
            now = dt_util.utcnow()
            self._armed_at = (self._armed_at or now.isoformat()) if mode == "simulation" else None
            self._script_armed_at = (self._script_armed_at or now) if mode == "preview" else None
            try:
                await self._save(self._events)
            except Exception:
                self._armed_at, self._script_armed_at = previous
                raise

    async def import_vehicle_limits(self):
        from .dispatch import validate_climate
        async with self._lock:
            candidate = validate_climate(self.hass, self._vehicle_id, self._climate_binding)
            minimum, maximum = candidate["min"], candidate["max"]
            step = candidate["step"] if candidate["step"] is not None else self._temperature_limits["step"]
            from math import isfinite, isclose
            if not all(isinstance(v, (int,float)) and isfinite(v) for v in (minimum,maximum,step)) or not 5 <= minimum <= maximum <= 40 or not 0.1 <= step <= 5:
                raise HomeAssistantError("Invalid reported vehicle temperature limits")
            if not isclose((maximum-minimum)/step, round((maximum-minimum)/step), abs_tol=1e-7):
                raise HomeAssistantError("Reported limits do not align with configured step")
            old = self._temperature_limits
            self._temperature_limits = {"min":minimum,"max":maximum,"step":step}
            try:
                if any(not self.valid_temperature(e.get("temperature",21)) for e in self._events):
                    raise HomeAssistantError("Existing activities do not fit imported limits")
                await self._save(self._events)
            except Exception:
                self._temperature_limits = old
                raise
