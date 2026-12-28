import unittest
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

spec = spec_from_file_location("temperature", Path(__file__).resolve().parents[1] / "custom_components/vehicle_climate_scheduler/temperature.py")
temperature = module_from_spec(spec)
spec.loader.exec_module(temperature)

class TemperatureTests(unittest.TestCase):
    def setUp(self):
        self.vehicle = {"min":15.5,"max":30,"step":None}
        self.profile = {"min":17,"max":25,"step":0.5}
    def test_observed_myskoda(self):
        temperature.validate_temperature(self.vehicle,self.profile,21)
    def test_missing_step_without_profile(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(self.vehicle,None,21)
    def test_outside_profile(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(self.vehicle,self.profile,26)
    def test_outside_vehicle(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(self.vehicle,{"min":10,"max":35,"step":0.5},31)
    def test_profile_step(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(self.vehicle,self.profile,21.25)
    def test_reported_step_not_overridden(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(dict(self.vehicle,step=1),self.profile,21)
    def test_invalid_reported_step(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(dict(self.vehicle,step=0),self.profile,21)
    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):
            temperature.validate_temperature(dict(self.vehicle,min=None),self.profile,21)
