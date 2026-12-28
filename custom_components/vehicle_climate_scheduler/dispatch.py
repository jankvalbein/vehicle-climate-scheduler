"""Single-target script adapter. Script internals are outside our control."""
import re
from math import isfinite, isclose
from homeassistant.helpers import entity_registry as er, device_registry as dr
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.util import dt as dt_util
from datetime import datetime
from homeassistant.exceptions import HomeAssistantError
from .const import DOMAIN
from .temperature import validate_temperature

# Adapter policy is owned by the integration, not by the browser or vehicle brand.
ADAPTER_CAPABILITIES = {
    "skoda": {"physical": True, "min_minutes": 10, "max_minutes": 30,
              "command_timeout": 120, "confirmation_timeout": 360},
    "tesla_fleet": {"physical": False},
}
PHYSICAL_PROVIDERS = frozenset(key for key, value in ADAPTER_CAPABILITIES.items() if value["physical"])
COMMAND_TIMEOUT_SECONDS = ADAPTER_CAPABILITIES["skoda"]["command_timeout"]
SKODA_CONFIRMATION_TIMEOUT_SECONDS = ADAPTER_CAPABILITIES["skoda"]["confirmation_timeout"]
SCHEDULING_MARGIN_SECONDS = 60

def duration_limits(binding, mode):
    policy = ADAPTER_CAPABILITIES.get(binding.get("provider"), {})
    if mode == "live":
        if not policy.get("physical"):
            return None
        return {"min": policy["min_minutes"], "max": policy["max_minutes"]}
    return {"min": 1, "max": 120}

def confirmation_timeout(binding):
    return ADAPTER_CAPABILITIES[binding["provider"]]["confirmation_timeout"]

def physical_duration_valid(binding, minutes):
    limits = duration_limits(binding, "live")
    return bool(limits and type(minutes) is int and limits["min"] <= minutes <= limits["max"])

def validate_binding(hass, vehicle_id, entity_id):
    if not re.fullmatch(r"script\.[a-z0-9_]+", entity_id or ""):
        raise HomeAssistantError("Select a single script entity")
    service = entity_id.split(".", 1)[1]
    if service in ("turn_on", "turn_off", "toggle", "reload") or not hass.services.has_service("script", service):
        raise HomeAssistantError("Script service unavailable")
    state = hass.states.get(entity_id)
    if state is None or state.state in ("unknown", "unavailable"):
        raise HomeAssistantError("Script entity unavailable")
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == vehicle_id:
            continue
        runtime = getattr(entry, "runtime_data", None)
        if isinstance(runtime, dict) and "calendar" in runtime:
            if runtime["calendar"]._script_entity == entity_id:
                raise HomeAssistantError("Script already assigned to another vehicle")

async def dispatch_once(hass, entity_id, row):
    if row.get("script_entity") != entity_id:
        raise HomeAssistantError("Script ownership mismatch")
    validate_binding(hass, row["vehicle_id"], entity_id)
    await hass.services.async_call("script", entity_id.split(".",1)[1], {
        "temperature": row["temperature"],
        "minutes": row["minutes"],
        "departure": row["departure"],
        "occurrence_id": row["key"],
        "vehicle_id": row["vehicle_id"],
    }, blocking=True)

def same_vehicle(hass, first_device, second_device):
    if not first_device or not second_device:
        return False
    if first_device == second_device:
        return True
    # The old and official Skoda integrations can register the same VIN separately.
    registry = dr.async_get(hass)
    first, second = registry.async_get(first_device), registry.async_get(second_device)
    def skoda_vin(device):
        if not device:
            return None
        identifiers = getattr(device, "identifiers", ()) or ()
        for provider, identifier in identifiers:
            if provider in ("myskoda", "skoda") and isinstance(identifier, str) and re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", identifier.upper()):
                return identifier.upper()
        serial = getattr(device, "serial_number", None)
        if any(provider in ("myskoda", "skoda") for provider, _ in identifiers) and isinstance(serial, str) and re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", serial.upper()):
            return serial.upper()
        return None
    a, b = skoda_vin(first), skoda_vin(second)
    return bool(a and b and a == b)

def climate_candidates(hass):
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    result = []
    for state in hass.states.async_all("climate"):
        entry = registry.async_get(state.entity_id)
        if not entry or not entry.device_id or entry.disabled_by:
            continue
        attrs = state.attributes
        if "heat_cool" not in attrs.get("hvac_modes", []) or not attrs.get("supported_features", 0) & ClimateEntityFeature.TARGET_TEMPERATURE:
            continue
        if entry.platform == "myskoda":
            continue
        if entry.platform == "skoda" and entry.translation_key != "air_conditioning":
            continue
        device = devices.async_get(entry.device_id)
        result.append({"entity_id":state.entity_id,"device_id":entry.device_id,"provider":entry.platform,
                       "name":attrs.get("friendly_name",state.entity_id),
                       "device_name":(device.name_by_user or device.name) if device else "",
                       "min":attrs.get("min_temp"),"max":attrs.get("max_temp"),"step":attrs.get("target_temp_step"),
                       "available":state.state not in ("unknown","unavailable")})
    return result

def validate_climate(hass, vehicle_id, binding, temperature=None, profile_limits=None):
    entity_id = binding.get("entity_id","")
    candidate = next((c for c in climate_candidates(hass) if c["entity_id"] == entity_id),None)
    if not candidate or not candidate["available"] or candidate["device_id"] != binding.get("device_id") or candidate["provider"] != binding.get("provider"):
        raise HomeAssistantError("Climate binding unavailable or changed")
    if not binding.get("generic_confirmed"):
        raise HomeAssistantError("Generic vehicle climate verification required")
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == vehicle_id:
            continue
        runtime = getattr(entry,"runtime_data",None)
        other = entry.data.get("climate_binding", {})
        if "climate_binding" not in entry.data and isinstance(runtime,dict) and "calendar" in runtime:
            other = runtime["calendar"]._climate_binding
        if other and (same_vehicle(hass, other.get("device_id"), candidate["device_id"]) or other.get("entity_id")==entity_id):
            raise HomeAssistantError("Vehicle already assigned to another profile")
    if hass.config.units.temperature_unit != "°C":
        raise HomeAssistantError("Climate adapter currently requires Celsius")
    if not hass.services.has_service("climate","set_temperature") or not hass.services.has_service("climate","set_hvac_mode"):
        raise HomeAssistantError("Climate actions unavailable")
    if temperature is not None:
        try:
            validate_temperature(candidate, profile_limits, temperature)
        except ValueError as exc:
            raise HomeAssistantError(str(exc)) from exc
    return candidate

async def dispatch_climate(hass, binding, row, profile_limits, permitted):
    """One-shot provider-specific start. The caller must durably reserve the attempt first."""
    from asyncio import timeout
    if binding.get("provider") not in PHYSICAL_PROVIDERS:
        raise HomeAssistantError("Unsupported physical climate provider")
    if not row.get("live_run"):
        raise HomeAssistantError("Official Skoda requires authorized live scheduling")
    if row.get("status") != "dispatch_pending" or not permitted():
        raise HomeAssistantError("No active physical pilot authorization")
    plan = preview_climate(hass, binding, row, profile_limits)
    entity_id = binding["entity_id"]
    initial_state = hass.states.get(entity_id)
    if binding.get("provider") == "skoda" and skoda_reported_temperature(hass, binding) is None:
        raise HomeAssistantError("Official Skoda reported target sensor unavailable")
    if not climate_reported_off(initial_state, binding):
        raise HomeAssistantError("Vehicle climate must be off before the pilot")
    for command in plan:
        if not permitted() or dt_util.utcnow() >= datetime.fromisoformat(row["departure"]):
            raise HomeAssistantError("Physical pilot authorization expired")
        validate_climate(hass, row["vehicle_id"], binding, row["temperature"], profile_limits)
        state = hass.states.get(entity_id)
        if not climate_reported_off(state, binding):
            raise HomeAssistantError("Vehicle climate no longer confirmed off; no further commands")
        domain, service = command["action"].split(".", 1)
        from time import monotonic
        started = monotonic()
        step = {"action": command["action"], "started_at": dt_util.utcnow().isoformat(),
                "timeout_seconds": COMMAND_TIMEOUT_SECONDS, "status": "pending"}
        row.setdefault("command_steps", []).append(step)
        try:
            async with timeout(COMMAND_TIMEOUT_SECONDS):
                await hass.services.async_call(domain, service, command["data"], blocking=True)
        except TimeoutError as exc:
            step["status"] = "timeout"
            raise HomeAssistantError(
                f"{command['action']} timed out after {COMMAND_TIMEOUT_SECONDS} seconds; outcome uncertain, no retry"
            ) from exc
        except Exception as exc:
            step["status"] = "error"
            raise HomeAssistantError(f"{command['action']}: {type(exc).__name__}: {exc}") from exc
        else:
            step["status"] = "returned"
        finally:
            step["elapsed_seconds"] = round(monotonic() - started, 2)
    if row.get("live_run"):
        from asyncio import sleep
        try:
            async with timeout(confirmation_timeout(binding)):
                while True:
                    state = hass.states.get(entity_id)
                    if not permitted():
                        raise HomeAssistantError("Start confirmation no longer authorized")
                    if climate_session_marker(state, row["temperature"], binding, hass):
                        row["start_confirmed_at"] = dt_util.utcnow().isoformat()
                        break
                    await sleep(1)
        except TimeoutError as exc:
            raise HomeAssistantError("Reported active climate confirmation timed out; check vehicle manually") from exc
    state = hass.states.get(entity_id)
    return {"reported_state": state.state if state else "unavailable",
            "reported_temperature": state.attributes.get("temperature") if state else None,
            "observed_at": dt_util.utcnow().isoformat()}


def preview_climate(hass, binding, row, profile_limits):
    """Validate the exact target and construct a call plan without side effects."""
    if row.get("climate_binding") != binding:
        raise HomeAssistantError("Climate ownership mismatch")
    validate_climate(hass,row["vehicle_id"],binding,row["temperature"],profile_limits)
    if binding.get("provider") == "myskoda":
        raise HomeAssistantError("Legacy MySkoda binding; reconfigure the vehicle")
    entity_id = binding["entity_id"]
    if binding.get("provider") == "skoda":
        return [{"action":"climate.set_temperature","data":{"entity_id":entity_id,"temperature":row["temperature"],"hvac_mode":"heat_cool"}}]
    return [
        {"action":"climate.set_temperature","data":{"entity_id":entity_id,"temperature":row["temperature"]}},
        {"action":"climate.set_hvac_mode","data":{"entity_id":entity_id,"hvac_mode":"heat_cool"}},
    ]


def climate_reported_off(state, binding):
    return (state is not None and state.state == "off"
            and (binding.get("provider") != "skoda" or state.attributes.get("hvac_action") == "off"))

def skoda_reported_temperature(hass, binding):
    """Use the separate polled sensor, not the optimistic climate target."""
    registry = er.async_get(hass)
    climate_entry = registry.async_get(binding["entity_id"])
    if climate_entry is None:
        return None
    for state in hass.states.async_all("sensor"):
        entry = registry.async_get(state.entity_id)
        if (entry and entry.platform == "skoda" and entry.device_id == binding["device_id"]
                and entry.config_entry_id == climate_entry.config_entry_id
                and entry.translation_key == "preset_temperature_value"):
            try:
                value = float(state.state)
                if state.attributes.get("unit_of_measurement") == "°F":
                    value = (value - 32) * 5 / 9
                elif state.attributes.get("unit_of_measurement") != "°C":
                    return None
                return value if isfinite(value) else None
            except (ValueError, TypeError):
                return None
    return None

def climate_session_marker(state, temperature, binding=None, hass=None):
    """Conservative HA continuity marker, not a vehicle-side session identifier."""
    if state is None or state.state != "heat_cool":
        return None
    try:
        if not isclose(float(state.attributes.get("temperature")), float(temperature), abs_tol=0.01):
            return None
    except (TypeError, ValueError):
        return None
    if binding and binding.get("provider") == "skoda":
        if state.attributes.get("hvac_action") not in ("heating", "cooling", "fan"):
            return None
        reported = skoda_reported_temperature(hass, binding)
        if reported is None or not isclose(reported, float(temperature), abs_tol=0.11):
            return None
    if state.attributes.get("preset_mode") not in (None, "none"):
        return None
    return state.last_changed.isoformat()

async def stop_climate(hass, binding, row, permitted):
    """Stop only an observed, uninterrupted session; never retry an uncertain stop."""
    from asyncio import timeout, sleep
    from time import monotonic
    if binding.get("provider") not in PHYSICAL_PROVIDERS or row.get("climate_binding") != binding or not permitted():
        raise HomeAssistantError("Stop authorization invalid")
    validate_climate(hass, row["vehicle_id"], binding)
    entity_id = binding["entity_id"]
    state = hass.states.get(entity_id)
    if climate_reported_off(state, binding):
        return "already_off"
    if not row.get("session_marker") or climate_session_marker(state, row["temperature"], binding, hass) != row["session_marker"]:
        raise HomeAssistantError("Climate continuity lost; manual stop required")
    step = {"action": "climate.set_hvac_mode (off)", "started_at": dt_util.utcnow().isoformat(),
            "timeout_seconds": COMMAND_TIMEOUT_SECONDS, "status": "pending"}
    row.setdefault("command_steps", []).append(step)
    started = monotonic()
    try:
        if not permitted() or climate_session_marker(hass.states.get(entity_id), row["temperature"], binding, hass) != row["session_marker"]:
            raise HomeAssistantError("Stop authorization or continuity lost")
        row["stop_requested_at"] = dt_util.utcnow().isoformat()
        async with timeout(COMMAND_TIMEOUT_SECONDS):
            await hass.services.async_call("climate", "set_hvac_mode",
                {"entity_id": entity_id, "hvac_mode": "off"}, blocking=True)
        step["status"] = "returned"
    except TimeoutError as exc:
        step["status"] = "timeout"
        raise HomeAssistantError("Climate stop timed out; check vehicle manually") from exc
    except Exception:
        step["status"] = "error"
        raise
    finally:
        step["elapsed_seconds"] = round(monotonic() - started, 2)
    try:
        async with timeout(confirmation_timeout(binding)):
            while True:
                state = hass.states.get(entity_id)
                if climate_reported_off(state, binding):
                    row["stop_confirmed_at"] = dt_util.utcnow().isoformat()
                    return "stop_reported_off"
                if not permitted():
                    raise HomeAssistantError("Stop confirmation authorization revoked")
                await sleep(1)
    except TimeoutError as exc:
        raise HomeAssistantError("Reported off confirmation timed out; check vehicle manually") from exc
