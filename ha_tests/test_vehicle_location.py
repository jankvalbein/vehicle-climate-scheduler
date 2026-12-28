from datetime import timedelta
from unittest.mock import patch
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from custom_components.vehicle_climate_scheduler.location import vehicle_tracker, read_location
from types import SimpleNamespace

MODULE = "custom_components.vehicle_climate_scheduler.location"
BINDING = {"entity_id":"climate.car","device_id":"car-a","provider":"skoda"}

def test_tracker_ownership():
    climate = SimpleNamespace(device_id="car-a",platform="skoda",config_entry_id="config-a",disabled_by=None)
    first = SimpleNamespace(entity_id="device_tracker.car_a",domain="device_tracker",platform="skoda",config_entry_id="config-a")
    foreign = SimpleNamespace(entity_id="device_tracker.other",domain="device_tracker",platform="skoda",config_entry_id="config-b")
    with patch(MODULE+".er.async_get") as registry, patch(MODULE+".er.async_entries_for_device") as entries:
        registry.return_value.async_get.return_value = climate
        entries.return_value = [first, foreign]
        assert vehicle_tracker(None,BINDING) == first.entity_id
        entries.assert_called_once_with(registry.return_value,"car-a",include_disabled_entities=False)
        entries.return_value = [first, first]
        assert vehicle_tracker(None,BINDING) is None
        assert vehicle_tracker(None,{**BINDING,"device_id":"car-b"}) is None

async def test_location_reporting(hass):
    entity = "device_tracker.car_a"
    attrs = {"source_type":"gps","latitude":60.0,"longitude":10.0}
    with patch(MODULE+".vehicle_tracker",return_value=entity):
        hass.states.async_set(entity,"home",attrs)
        assert read_location(hass,BINDING,dt_util.utcnow()).valid
        assert not read_location(hass,BINDING,dt_util.utcnow()+timedelta(minutes=31)).valid
        for state, attributes in [("unknown",attrs),("unavailable",attrs),("home",{**attrs,"latitude":91}),("home",{**attrs,"longitude":"nan"}),("home",{**attrs,"source_type":"router"})]:
            hass.states.async_set(entity,state,attributes)
            assert not read_location(hass,BINDING,dt_util.utcnow()).valid
