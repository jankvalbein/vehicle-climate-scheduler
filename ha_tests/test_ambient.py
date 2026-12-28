import pytest
from custom_components.vehicle_climate_scheduler.ambient import as_celsius, evaluate_ambient

@pytest.mark.parametrize("value,unit,expected", [(32,"°F",0),(68,"°F",20),(5.6,"°C",5.6),("23","°C",23)])
def test_convert(value, unit, expected):
    assert as_celsius(value, unit) == pytest.approx(expected)

@pytest.mark.parametrize("value,unit", [(None,"°C"),("unknown","°C"),("nan","°C"),(float("inf"),"°F"),(True,"°C"),(23,"K"),(101,"°C")])
def test_invalid_observation(value, unit):
    assert as_celsius(value, unit) is None

@pytest.mark.parametrize("ambient,expected", [(5.6,True),(12.9,True),(13,False),(23,False),(33,False),(33.1,True),(40,True)])
def test_symmetric_tolerance(ambient, expected):
    decision = evaluate_ambient(enabled=True,override=False,target_celsius=23,tolerance_celsius=10,observation=ambient,unit="°C",source_valid=True)
    assert decision.permitted is expected
    assert decision.difference_celsius == pytest.approx(abs(23-ambient))

def test_missing_stale_or_unverified_source():
    result = evaluate_ambient(enabled=True,override=False,target_celsius=23,tolerance_celsius=10,observation=5.6,unit="°C",source_valid=False)
    assert not result.permitted
    assert result.reason == "ambient_unavailable"

@pytest.mark.parametrize("enabled,override,reason", [(False,False,"ambient_disabled"),(True,True,"ambient_override")])
def test_opt_out(enabled, override, reason):
    result = evaluate_ambient(enabled=enabled,override=override,target_celsius=23,tolerance_celsius=10)
    assert result.permitted
    assert result.reason == reason

@pytest.mark.parametrize("tolerance", [-1,31,float("nan"),True,"invalid"])
def test_invalid_policy(tolerance):
    assert not evaluate_ambient(enabled=True,override=False,target_celsius=23,tolerance_celsius=tolerance,observation=5.6,unit="°C",source_valid=True).permitted
