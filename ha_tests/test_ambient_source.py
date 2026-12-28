from datetime import timedelta
from homeassistant.util import dt as dt_util
from custom_components.vehicle_climate_scheduler.ambient_source import read_ambient

async def test_weather_source(hass):
    hass.states.async_set("weather.local", "rainy", {"temperature":5.6,"temperature_unit":"°C"})
    observation = read_ambient(hass, "weather.local", dt_util.utcnow())
    assert observation.valid
    assert observation.temperature_celsius == 5.6

async def test_sensor_fahrenheit(hass):
    hass.states.async_set("sensor.outside", "68", {"device_class":"temperature","unit_of_measurement":"°F"})
    assert read_ambient(hass, "sensor.outside", dt_util.utcnow()).temperature_celsius == 20

async def test_stale_report(hass):
    hass.states.async_set("weather.local", "cloudy", {"temperature":5,"temperature_unit":"°C"})
    observation = read_ambient(hass, "weather.local", dt_util.utcnow()+timedelta(minutes=91))
    assert not observation.valid
    assert observation.reason == "ambient_stale"

async def test_bad_or_missing_source(hass):
    now = dt_util.utcnow()
    assert not read_ambient(hass, "weather.missing", now).valid
    assert not read_ambient(hass, "climate.car", now).valid
    hass.states.async_set("sensor.power", "10", {"unit_of_measurement":"W"})
    assert not read_ambient(hass, "sensor.power", dt_util.utcnow()).valid
    hass.states.async_set("weather.local", "unavailable", {"temperature":5,"temperature_unit":"°C"})
    assert not read_ambient(hass, "weather.local", dt_util.utcnow()).valid
    hass.states.async_set("weather.local", "cloudy", {"temperature":5})
    assert not read_ambient(hass, "weather.local", dt_util.utcnow()).valid
