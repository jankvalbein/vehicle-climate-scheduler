"""Native HA administrative configuration for independent vehicle profiles."""
import voluptuous as vol
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from .const import DOMAIN
from .dispatch import climate_candidates, validate_climate, PHYSICAL_PROVIDERS, skoda_reported_temperature, same_vehicle, physical_duration_valid
from .temperature import validate_temperature
from .location import vehicle_tracker
from .holiday_calendars import COUNTRIES

def physical_approval_retained(options, binding, guard):
    """Existing live mode is evidence of explicit approval for this exact scope."""
    return (options.get("mode") == "live" and bool(binding)
            and options.get("live_binding") == binding
            and options.get("native_safety") is True
            and options.get("live_guard", "") == guard)

def runtime_calendar(entry):
    runtime = getattr(entry, "runtime_data", None)
    return runtime.get("calendar") if isinstance(runtime, dict) else None

async def migrate_legacy_bindings(hass):
    """Reserve bindings even for disabled or failed-to-load legacy profiles."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        if "climate_binding" in entry.data:
            continue
        store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.departures")
        data = await store.async_load()
        if data is not None and data.get("vehicle_id") != entry.entry_id:
            raise HomeAssistantError("Calendar ownership mismatch")
        if data is not None and not isinstance(data.get("climate_binding", {}), dict):
            raise HomeAssistantError("Invalid legacy climate binding")
        # Recheck after the await; an explicit empty binding is authoritative.
        if "climate_binding" not in entry.data:
            hass.config_entries.async_update_entry(entry, data={**entry.data, "climate_binding": (data or {}).get("climate_binding", {})})

def choices(hass, entry_id=None):
    occupied = set()
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == entry_id:
            continue
        cal = runtime_calendar(entry)
        binding = entry.data.get("climate_binding", cal._climate_binding if cal else {})
        if binding:
            occupied.add(binding.get("device_id"))
    return {c["entity_id"]:c for c in climate_candidates(hass)
            if c["available"] and c["provider"] in ("skoda","tesla_fleet") and not any(same_vehicle(hass, c["device_id"], device) for device in occupied)}

def binding_for(hass, entity_id, entry_id=None):
    if not entity_id:
        return {}
    candidate = choices(hass, entry_id).get(entity_id)
    if candidate is None:
        raise HomeAssistantError("Vehicle unavailable or assigned")
    return {**{k:candidate[k] for k in ("entity_id","device_id","provider")}, "generic_confirmed":True}

def localized(hass, english, norwegian):
    return norwegian if hass.config.language in ("nb", "nb-NO", "no", "nn") else english

def binding_schema(hass, entry_id=None, current="", name=None):
    items = {"":localized(hass,"No vehicle (simulation only)","Ingen bil (kun simulering)")}
    items.update({key:f"{c['device_name'] or c['name']} · {c['provider']} · {key}" for key,c in choices(hass,entry_id).items()})
    if current and current not in items:
        items[current] = current + localized(hass," (unavailable)"," (utilgjengelig)")
    schema = {vol.Required("entity_id",default=current):vol.In(items),
              vol.Required("confirmed",default=False):bool}
    if name is not None:
        schema = {vol.Required("name",default=name):str, **schema}
    return vol.Schema(schema)

class VehicleClimateConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        try:
            await migrate_legacy_bindings(self.hass)
        except (HomeAssistantError, ValueError, OSError):
            return self.async_abort(reason="legacy_binding_unavailable")
        errors = {}
        if user_input is not None:
            name = user_input["name"].strip()
            if not name:
                errors["name"] = "invalid_name"
            elif user_input["entity_id"] and not user_input["confirmed"]:
                errors["confirmed"] = "confirm_vehicle"
            else:
                try:
                    binding = binding_for(self.hass,user_input["entity_id"])
                except HomeAssistantError:
                    errors["entity_id"] = "invalid_vehicle"
                else:
                    return self.async_create_entry(title=name,data={"name":name,"climate_binding":binding},options={"native_safety":True})
        return self.async_show_form(step_id="user",data_schema=binding_schema(self.hass,name=""),errors=errors)

    async def async_step_reconfigure(self,user_input=None):
        try:
            await migrate_legacy_bindings(self.hass)
        except (HomeAssistantError, ValueError, OSError):
            return self.async_abort(reason="legacy_binding_unavailable")
        entry = self._get_reconfigure_entry()
        cal = runtime_calendar(entry)
        current = entry.data.get("climate_binding", cal._climate_binding if cal else {})
        errors = {}
        if user_input is not None:
            if user_input["entity_id"] and not user_input["confirmed"]:
                errors["confirmed"] = "confirm_vehicle"
            else:
                try:
                    binding = binding_for(self.hass,user_input["entity_id"],entry.entry_id)
                except HomeAssistantError:
                    errors["entity_id"] = "invalid_vehicle"
                else:
                    if binding != current:
                        if cal is not None:
                            await cal.set_safety_inhibited(True)
                        else:
                            await Store(self.hass, 1, f"{DOMAIN}.{entry.entry_id}.safety").async_save({"binding":binding,"inhibited":True})
                        options = {**entry.options, "met_confirmed":False, "met_binding":{}}
                        if options.get("mode") == "live":
                            options.update(mode="off", live_binding={})
                        if options.get("ambient_mode") == "met":
                            options["ambient_mode"] = "off"
                        self.hass.config_entries.async_update_entry(entry, options=options)
                    return self.async_update_reload_and_abort(entry,data_updates={"climate_binding":binding},reason="reconfigure_successful")
        return self.async_show_form(step_id="reconfigure",data_schema=binding_schema(self.hass,entry.entry_id,current.get("entity_id","")),errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return VehicleOptionsFlow()

class VehicleOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self,user_input=None):
        entry = self.config_entry
        cal = runtime_calendar(entry)
        if cal is None:
            return self.async_abort(reason="profile_unavailable")
        limits = cal._temperature_limits
        errors = {}
        if user_input is not None:
            from math import isfinite,isclose
            low,high,step = (user_input[k] for k in ("minimum","maximum","step"))
            requested = {"min":low,"max":high,"step":step}
            mode = user_input["mode"]
            default_temperature = user_input["default_temperature"]
            default_minutes = user_input["default_minutes"]
            binding = entry.data.get("climate_binding",cal._climate_binding)
            candidate = None
            timezone_name = user_input["timezone"]
            try:
                ZoneInfo(timezone_name)
            except (ValueError, ZoneInfoNotFoundError):
                errors["timezone"] = "invalid_timezone"
            if not errors and timezone_name != cal._profile.timezone_name and cal._events:
                errors["timezone"] = "timezone_has_events"
            ambient_mode = user_input.get("ambient_mode", entry.options.get("ambient_mode", "off"))
            ambient_entity = user_input.get("ambient_entity", entry.options.get("ambient_entity", ""))
            ambient_tolerance = user_input.get("ambient_tolerance", entry.options.get("ambient_tolerance", 10))
            if ambient_mode not in ("off", "fixed", "zone", "met"):
                errors["ambient_mode"] = "ambient_invalid_mode"
            elif not isfinite(ambient_tolerance) or not 0 <= ambient_tolerance <= 30:
                errors["ambient_tolerance"] = "ambient_invalid_tolerance"
            elif ambient_mode in ("zone", "met") and not vehicle_tracker(self.hass, binding):
                errors["ambient_mode"] = "ambient_no_tracker"
            if errors:
                pass
            elif not all(isfinite(v) for v in (low,high,step)) or not 5<=low<=high<=40 or not .1<=step<=5 or not isclose((high-low)/step,round((high-low)/step),abs_tol=1e-7):
                errors["base"]="invalid_limits"
            elif not 1 <= default_minutes <= 120:
                errors["default_minutes"]="invalid_duration"
            elif mode=="live" and (binding.get("provider") not in PHYSICAL_PROVIDERS
                    or not (user_input.get("live_confirmed") is True or physical_approval_retained(entry.options, binding, user_input.get("live_guard", "")))
                    or (user_input.get("live_guard") and (
                        not user_input["live_guard"].startswith("binary_sensor.")
                        or self.hass.states.get(user_input["live_guard"]) is None))):
                errors["mode"]="live_requirements"
            elif mode=="live" and not physical_duration_valid(binding, default_minutes):
                errors["default_minutes"]="physical_duration"
            elif mode=="preview" and not binding:
                errors["mode"]="invalid_vehicle"
            else:
                try:
                    if binding and mode != "off":
                        candidate=validate_climate(self.hass,entry.entry_id,binding)
                        if mode == "live" and binding.get("provider") == "skoda" and skoda_reported_temperature(self.hass, binding) is None:
                            raise HomeAssistantError("Official Skoda reported target sensor unavailable")
                        validate_temperature(candidate,requested,low)
                        validate_temperature(candidate,requested,high)
                    validate_temperature(candidate or requested, requested, default_temperature)
                    for event in cal._events:
                        validate_temperature(candidate or requested,requested,event.get("temperature",21))
                except (ValueError,HomeAssistantError):
                    errors["base"]="incompatible_limits"
                else:
                    options = {**entry.options,"temperature_limits":requested,"mode":mode,"default_temperature":default_temperature,"default_minutes":default_minutes,"timezone":timezone_name,"country":user_input["country"],"native_safety":True,"live_guard":user_input.get("live_guard",""),"live_binding":dict(binding) if mode=="live" else {}, "ambient_mode":ambient_mode, "ambient_entity":ambient_entity, "ambient_tolerance":ambient_tolerance}
                    self._pending_options = options
                    if ambient_mode == "met":
                        return await self.async_step_ambient_met()
                    options.update(met_confirmed=False, met_binding={})
                    if ambient_mode == "zone":
                        return await self.async_step_ambient_zone_settings()
                    if ambient_mode == "fixed":
                        return await self.async_step_ambient_fixed()
                    return self.async_create_entry(title="",data=options)
        guard_choices = {"": localized(self.hass,"Native safety inhibit only","Kun innebygd sikkerhetssperre")}
        guard_choices.update({state.entity_id: f"{state.attributes.get('friendly_name',state.entity_id)} · {state.entity_id}" for state in self.hass.states.async_all("binary_sensor")})
        selected_guard = entry.options.get("live_guard", "")
        if selected_guard and selected_guard not in guard_choices:
            guard_choices[selected_guard] = selected_guard + localized(self.hass," (unavailable)"," (utilgjengelig)")
        schema=vol.Schema({
            vol.Required("country",default=entry.options.get("country", "NO")):vol.In({**COUNTRIES, "NO":localized(self.hass,"Norway","Norge")}),
            vol.Required("timezone",default=cal._profile.timezone_name):str,
            vol.Required("minimum",default=limits["min"]):vol.Coerce(float),
            vol.Required("maximum",default=limits["max"]):vol.Coerce(float),
            vol.Required("step",default=limits["step"]):vol.Coerce(float),
            vol.Required("default_temperature",default=cal.default_temperature()):vol.Coerce(float),
            vol.Required("default_minutes",default=cal._default_minutes):vol.All(int,vol.Range(min=1,max=120)),
            vol.Required("mode",default=entry.options.get("mode","simulation" if cal._armed_at else "off")):vol.In({"off":localized(self.hass,"Disabled","Deaktivert"),"simulation":localized(self.hass,"Simulation","Simulering"),"preview":localized(self.hass,"Adapter preview","Adaptertest"),"live":localized(self.hass,"Physical climate scheduling (Škoda pilot)","Fysisk klimastyring (Škoda-pilot)")}),
            vol.Optional("live_guard",default=selected_guard):vol.In(guard_choices),
            vol.Optional("live_confirmed",default=False):bool,
            vol.Optional("ambient_mode",default=entry.options.get("ambient_mode","off")):vol.In({
                "off":localized(self.hass,"Always precondition","Alltid klimatiser"),
                "fixed":localized(self.hass,"Fixed temperature source","Fast temperaturkilde"),
                "zone":localized(self.hass,"Temperature by HA zone","Temperatur basert på HA-soner"),
                "met":localized(self.hass,"Automatic weather at vehicle location (MET)","Automatisk vær ved bilens posisjon (MET)")})})
        binding = entry.data.get("climate_binding", cal._climate_binding)
        candidate = next((c for c in climate_candidates(self.hass) if c["entity_id"] == binding.get("entity_id")), None)
        reported = candidate or {}
        return self.async_show_form(step_id="init",data_schema=self.add_suggested_values_to_schema(schema,user_input or {}),errors=errors,description_placeholders={
            "vehicle": binding.get("entity_id") or "—",
            "reported_min": str(reported.get("min") if reported.get("min") is not None else "—"),
            "reported_max": str(reported.get("max") if reported.get("max") is not None else "—"),
            "reported_step": str(reported.get("step") if reported.get("step") is not None else "—"),
        })


    def _tolerance_field(self):
        return vol.Required("ambient_tolerance",default=self._pending_options.get("ambient_tolerance",10))

    async def async_step_ambient_fixed(self,user_input=None):
        options = self._pending_options
        sources = temperature_sources(self.hass)
        selected = options.get("ambient_entity","")
        if user_input is not None:
            if user_input["ambient_entity"] in sources:
                return self.async_create_entry(title="",data={**options,**user_input})
        # Weather entities first; sensors are explicit choices, not presumed outdoors.
        weather = {k:v for k,v in sources.items() if k.startswith("weather.")}
        if selected in sources and selected not in weather:
            weather[selected] = sources[selected]
        fields = {vol.Required("ambient_entity",default=selected):vol.In({
            **weather, **{k:v for k,v in sources.items() if k not in weather}}),
            self._tolerance_field():vol.All(vol.Coerce(float),vol.Range(min=0,max=30))}
        return self.async_show_form(step_id="ambient_fixed",data_schema=vol.Schema(fields),
            errors={"ambient_entity":"ambient_invalid_source"} if user_input is not None else {})

    async def async_step_ambient_zone_settings(self,user_input=None):
        if user_input is not None:
            self._pending_options.update(user_input)
            return await self.async_step_ambient_zones()
        return self.async_show_form(step_id="ambient_zone_settings",data_schema=vol.Schema({
            self._tolerance_field():vol.All(vol.Coerce(float),vol.Range(min=0,max=30))}))

    async def async_step_ambient_met(self, user_input=None):
        """Separate consent for external weather requests; never fetch from a form."""
        options = self._pending_options
        entry = self.config_entry
        binding = entry.data.get("climate_binding", {})
        from .met_runtime import authorized
        already = authorized(entry.options, binding)
        errors = {}
        if user_input is not None:
            if not vehicle_tracker(self.hass, binding):
                errors["base"] = "ambient_no_tracker"
            elif user_input.get("met_confirmed") is not True:
                errors["met_confirmed"] = "met_consent_required"
            else:
                return self.async_create_entry(title="", data={**options,
                    "met_confirmed":True, "met_binding":dict(binding), "ambient_tolerance":user_input.get("ambient_tolerance",options["ambient_tolerance"])})
        return self.async_show_form(step_id="ambient_met",
            data_schema=vol.Schema({vol.Required("met_confirmed",default=already):bool,
                self._tolerance_field():vol.All(vol.Coerce(float),vol.Range(min=0,max=30))}),
            errors=errors,
            description_placeholders={"met_terms_url": "https://docs.api.met.no/doc/TermsOfService.html"})

    async def async_step_ambient_zones(self,user_input=None):
        """Map each HA zone to an existing weather or temperature entity."""
        options = self._pending_options
        sources = temperature_sources(self.hass)
        zones = {state.entity_id:state for state in self.hass.states.async_all("zone")}
        previous = options.get("ambient_zones", {})
        fields = {}
        choices = {"":localized(self.hass,"Not mapped","Ikke tilordnet"), **sources}
        for zone_id in sorted(zones):
            default = previous.get(zone_id, "")
            zone_choices = dict(choices)
            if default and default not in zone_choices:
                zone_choices[default] = default + localized(self.hass," (unavailable)"," (utilgjengelig)")
            fields[vol.Optional(zone_id,default=default)] = vol.In(zone_choices)
        errors = {}
        if user_input is not None:
            mappings = {key:value for key,value in user_input.items() if value}
            if not mappings or any(key not in zones or value not in sources for key,value in mappings.items()):
                errors["base"] = "ambient_invalid_mapping"
            else:
                return self.async_create_entry(title="",data={**options,"ambient_zones":mappings})
        return self.async_show_form(step_id="ambient_zones",data_schema=vol.Schema(fields),errors=errors)

def temperature_sources(hass):
    """Eligible source identities; runtime validation remains authoritative."""
    return {state.entity_id: f"{state.attributes.get('friendly_name',state.entity_id)} · {state.entity_id}"
        for state in (hass.states.async_all("weather")+hass.states.async_all("sensor"))
        if state.domain == "weather" or state.attributes.get("device_class") == "temperature"}
