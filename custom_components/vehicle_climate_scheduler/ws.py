"""Admin-only WebSocket interface for the shared profile matrix."""
import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.exceptions import HomeAssistantError
from .const import DOMAIN, VERSION
from .holidays_no import holidays_for_year

def calendars(hass):
    return {entry.entry_id: (entry, entry.runtime_data["calendar"]) for entry in hass.config_entries.async_entries(DOMAIN) if isinstance(getattr(entry, "runtime_data", None), dict) and "calendar" in entry.runtime_data and entry.state.value == "loaded"}

def register(hass):
    for handler in (snapshot, holiday, settings, save_departure, delete_departure, planning_defaults, planning_preview, control_activity, save_vacation, delete_vacation):
        websocket_api.async_register_command(hass, handler)

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/snapshot", vol.Required("year"): vol.All(int, vol.Range(min=1900, max=2200))})
@websocket_api.require_admin
@websocket_api.async_response
async def snapshot(hass, connection, msg):
    connection.send_result(msg["id"], {"version": VERSION, "frontend_status": hass.data.get(DOMAIN + "_frontend_status", "pending"), "profiles": [dict(calendar.admin_snapshot(), **calendar.holiday_snapshot(msg["year"]), name=entry.title) for entry, calendar in calendars(hass).values()], "holidays": [{"id": identity, "date": day.isoformat()} for day, identity in sorted(holidays_for_year(msg["year"]))]})

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/holiday", vol.Required("vehicle_id"): str, vol.Required("holiday_id"): str, vol.Required("active"): bool})
@websocket_api.require_admin
@websocket_api.async_response
async def holiday(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].set_holiday(msg["holiday_id"], msg["active"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/settings", vol.Required("vehicle_id"): str, vol.Required("uid"): str, vol.Required("temperature"): vol.Coerce(float), vol.Required("minutes"): int, vol.Required("enabled"): bool, vol.Required("holiday_policy"): str, vol.Required("allowed_holidays"): [str]})
@websocket_api.require_admin
@websocket_api.async_response
async def settings(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].update_settings(msg["uid"], msg["temperature"], msg["minutes"], msg["enabled"], msg["holiday_policy"], msg["allowed_holidays"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/save_departure", vol.Required("vehicle_id"): str, vol.Optional("uid", default=""): str, vol.Required("summary"): str, vol.Required("start_date"): str, vol.Required("departure_time"): str, vol.Required("weekdays"): [vol.All(int, vol.Range(min=1,max=7))], vol.Required("end_date"): str, vol.Required("temperature"): vol.Coerce(float), vol.Required("minutes"): int, vol.Required("enabled"): bool, vol.Required("holiday_policy"): str, vol.Required("allowed_holidays"): [str], vol.Optional("ambient_override"): bool, vol.Optional("return_time"): str, vol.Optional("return_day_offset"): int, vol.Optional("vacation_scope"): vol.In(["outside","always","vacation_only"]), vol.Optional("vacation_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def save_departure(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].save_departure(**{k:v for k,v in msg.items() if k not in ("type","id","vehicle_id")})
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/delete_departure", vol.Required("vehicle_id"): str, vol.Required("uid"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def delete_departure(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].async_delete_event(msg["uid"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])



@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/planning_defaults", vol.Required("vehicle_id"): str, vol.Optional("minutes"): int})
@websocket_api.require_admin
@websocket_api.async_response
async def planning_defaults(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        result = target[1].planning_defaults(msg.get("minutes"))
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"], result)

@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/planning_preview", vol.Required("vehicle_id"): str, vol.Optional("uid", default=""): str, vol.Required("start_date"): str, vol.Required("departure_time"): str, vol.Required("weekdays"): [vol.All(int, vol.Range(min=1,max=7))], vol.Required("end_date"): str, vol.Required("minutes"): int, vol.Required("holiday_policy"): str, vol.Required("allowed_holidays"): [str], vol.Optional("return_time"): str, vol.Optional("return_day_offset"): int, vol.Optional("vacation_scope"): vol.In(["outside","always","vacation_only"]), vol.Optional("vacation_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def planning_preview(hass, connection, msg):
    from datetime import date, time, datetime, timezone
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    cal = target[1]
    try:
        clock = time.fromisoformat(msg["departure_time"])
        local = datetime.combine(date.fromisoformat(msg["start_date"]), clock, cal._zone)
        start = local.astimezone(timezone.utc)
        if clock.tzinfo is not None or start.astimezone(cal._zone).replace(tzinfo=None) != local.replace(tzinfo=None):
            raise ValueError("Invalid local departure time")
        prior = next((e for e in cal._events if e["uid"] == msg["uid"]), {})
        same_anchor = prior.get("start") == start.isoformat() and prior.get("weekdays", []) == sorted(set(msg["weekdays"]))
        event = {"uid": msg["uid"] or "preview", "start": start.isoformat(),
            "weekdays": msg["weekdays"], "end_date": msg["end_date"] or None,
            "minutes": msg["minutes"], "holiday_policy": msg["holiday_policy"],
            "allowed_holidays": msg["allowed_holidays"],
            "paused_from": prior.get("paused_from") if msg["weekdays"] else None,
            "paused_until": prior.get("paused_until") if msg["weekdays"] else None}
        for field in ("return_time", "return_day_offset", "vacation_scope", "vacation_id"):
            if field in prior:
                event[field] = prior[field]
        if same_anchor:
            for field in ("cancelled_dates", "cancelled_outbound_dates", "cancelled_return_dates"):
                if field in prior:
                    event[field] = prior[field]
        if not set(msg["allowed_holidays"]) <= cal._holiday_calendar.ids:
            raise HomeAssistantError("Unknown holiday")
        cal.apply_return_options(event, msg.get("return_time"), msg.get("return_day_offset"))
        cal.apply_vacation_options(event, msg.get("vacation_scope"), msg.get("vacation_id"))
        result = cal.validate_planning(event)
    except (HomeAssistantError, ValueError, TypeError, OverflowError) as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({
    vol.Required("type"): DOMAIN+"/control_activity",
    vol.Required("vehicle_id"): str,
    vol.Required("uid"): str,
    vol.Required("action"): vol.In(["cancel","restore","pause","resume","disable","enable"]),
    vol.Optional("day",default=""): str, vol.Optional("leg",default="both"): vol.In(["both","outbound","return"])})
@websocket_api.require_admin
@websocket_api.async_response
async def control_activity(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].control_activity(msg["uid"],msg["action"],msg["day"],msg["leg"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/save_vacation",
    vol.Required("vehicle_id"): str, vol.Optional("vacation_id", default=""): str,
    vol.Required("name"): str, vol.Required("start_date"): str, vol.Required("end_date"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def save_vacation(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        identity = await target[1].save_vacation(msg["vacation_id"], msg["name"], msg["start_date"], msg["end_date"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"], {"vacation_id": identity})


@websocket_api.websocket_command({vol.Required("type"): DOMAIN+"/delete_vacation",
    vol.Required("vehicle_id"): str, vol.Required("vacation_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def delete_vacation(hass, connection, msg):
    target = calendars(hass).get(msg["vehicle_id"])
    if target is None:
        connection.send_error(msg["id"], "not_found", "Vehicle not loaded")
        return
    try:
        await target[1].delete_vacation(msg["vacation_id"])
    except HomeAssistantError as exc:
        connection.send_error(msg["id"], "invalid_request", str(exc))
        return
    connection.send_result(msg["id"])
