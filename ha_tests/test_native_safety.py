from custom_components.vehicle_climate_scheduler.safety import SafetyControl, guard_permits

def test_default_and_independence():
    first, second = SafetyControl(), SafetyControl()
    assert not first.permits() and not second.permits()
    first.set_inhibited(False)
    assert first.permits() and not second.permits()
    assert not SafetyControl().permits()

def test_revocation_invalidates_old_authorization_even_after_rearming():
    control = SafetyControl()
    control.set_inhibited(False)
    generation = control.generation
    assert control.permits(generation)
    control.set_inhibited(True)
    assert not control.permits(generation)
    control.set_inhibited(False)
    assert control.permits()
    assert not control.permits(generation)

async def test_optional_external_guard(hass):
    entity = "binary_sensor.test_vcs_guard"
    assert guard_permits(hass, "")
    assert not guard_permits(hass, entity)
    for state in ("on","unknown","unavailable"):
        hass.states.async_set(entity, state)
        assert not guard_permits(hass, entity)
    hass.states.async_set(entity, "off")
    assert guard_permits(hass, entity)
    assert not guard_permits(hass,"sensor.test_vcs_guard")


def test_legacy_options_migration_preserves_restrictions():
    from custom_components.vehicle_climate_scheduler import native_safety_options
    legacy = {"mode":"live", "live_guard":"binary_sensor.legacy_guard",
              "live_binding":{"provider":"skoda"}, "default_minutes":20}
    migrated = native_safety_options(legacy)
    assert migrated == {**legacy, "native_safety":True}
    assert "native_safety" not in legacy
    assert native_safety_options(migrated) == migrated
    assert not SafetyControl().permits()

async def test_native_switch_rearming_and_profile_isolation(hass):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from homeassistant.helpers.storage import Store
    from custom_components.vehicle_climate_scheduler.calendar import DepartureCalendar
    from custom_components.vehicle_climate_scheduler.switch import SafetyInhibitSwitch
    from homeassistant.util import dt as dt_util
    zone = await dt_util.async_get_time_zone("Europe/Oslo")
    def profile(name):
        binding = {"entity_id":f"climate.{name}","device_id":name,"provider":"skoda"}
        entry = SimpleNamespace(entry_id=name,title=name,data={"climate_binding":binding},
            options={"native_safety":True,"mode":"live","live_binding":binding},runtime_data={})
        cal = DepartureCalendar(entry,Store(hass,1,f"test.{name}.departures"),[],zone,[])
        cal.hass = hass
        cal._active = True
        cal._climate_binding = binding
        cal._safety_store = Store(hass,1,f"test.{name}.safety")
        entry.runtime_data["calendar"] = cal
        switch = SafetyInhibitSwitch(entry)
        switch.async_write_ha_state = Mock()
        return cal, switch
    first, switch = profile("first")
    second, other = profile("second")
    assert switch.available and switch.is_on and other.is_on
    before = dt_util.utcnow()
    await switch.async_turn_off()
    assert not switch.is_on and other.is_on
    assert first._live_armed_at >= before
    assert (await first._safety_store.async_load())["inhibited"] is False
    generation = first.safety.generation
    await switch.async_turn_on()
    assert (await first._safety_store.async_load())["inhibited"] is True
    await switch.async_turn_off()
    assert not first.safety.permits(generation)
    assert not second.safety.permits()
    assert await second._safety_store.async_load() is None
