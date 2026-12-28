from unittest.mock import patch
from homeassistant.util import dt as dt_util
from custom_components.vehicle_climate_scheduler.location import VehicleLocation
from custom_components.vehicle_climate_scheduler.ambient_resolver import resolve_local

MODULE = "custom_components.vehicle_climate_scheduler.ambient_resolver"

async def test_location_mapped_sources(hass):
    hass.states.async_set("zone.home", "0", {"latitude":60,"longitude":10,"radius":100})
    hass.states.async_set("zone.work", "0", {"latitude":61,"longitude":10,"radius":100})
    hass.states.async_set("weather.home", "cloudy", {"temperature":5,"temperature_unit":"°C"})
    hass.states.async_set("sensor.work", "12", {"device_class":"temperature","unit_of_measurement":"°C"})
    mappings = {"zone.home":"weather.home","zone.work":"sensor.work"}
    with patch(MODULE+".read_location",return_value=VehicleLocation(61,10)) as reader:
        assert resolve_local(hass,{},mappings,dt_util.utcnow()).temperature_celsius == 12
        reader.return_value = VehicleLocation(60,10)
        assert resolve_local(hass,{},mappings,dt_util.utcnow()).temperature_celsius == 5
        reader.return_value = VehicleLocation(62,10)
        assert resolve_local(hass,{},mappings,dt_util.utcnow()).reason == "ambient_zone_unmapped"
        reader.return_value = VehicleLocation()
        assert not resolve_local(hass,{},mappings,dt_util.utcnow()).valid

async def test_overlapping_zones_are_ambiguous(hass):
    for entity in ("zone.a","zone.b"):
        hass.states.async_set(entity,"0",{"latitude":60,"longitude":10,"radius":100})
    with patch(MODULE+".read_location",return_value=VehicleLocation(60,10)):
        result = resolve_local(hass,{},{"zone.a":"weather.a","zone.b":"weather.b"},dt_util.utcnow())
        assert result.reason == "ambient_zone_ambiguous"
        assert not result.valid
