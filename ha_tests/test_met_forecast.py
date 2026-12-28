from datetime import datetime, timedelta, timezone
import pytest
from custom_components.vehicle_climate_scheduler.met_forecast import location_key, forecast_temperature

NOW = datetime(2026, 12, 9, 12, tzinfo=timezone.utc)

def payload():
    return {"properties":{"meta":{"updated_at":NOW.isoformat(),"units":{"air_temperature":"celsius"}},
        "timeseries":[{"time":(NOW+timedelta(minutes=30)).isoformat(),"data":{"instant":{"details":{"air_temperature":5.6}}}}]}}

def test_location_precision():
    assert location_key(60.123456, 10.987654) == (60.12, 10.99)

@pytest.mark.parametrize("lat,lon", [(91,10),(60,181),(float("nan"),10),(True,10)])
def test_invalid_location(lat,lon):
    with pytest.raises(ValueError):
        location_key(lat,lon)

def test_valid_forecast():
    result = forecast_temperature(payload(), NOW)
    assert result.temperature_celsius == 5.6
    assert result.reason == "forecast_estimate"

def test_missing_invalid_stale_forecast():
    assert not forecast_temperature({},NOW).valid
    data = payload()
    data["properties"]["meta"]["units"]["air_temperature"] = "fahrenheit"
    assert not forecast_temperature(data,NOW).valid
    assert not forecast_temperature(payload(),NOW+timedelta(hours=13)).valid
    assert not forecast_temperature(payload(),NOW+timedelta(hours=2)).valid
