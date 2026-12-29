"""Regression tests for generated data, identity boundaries and recurrence."""
from datetime import date, datetime, time, timezone
import importlib
from pathlib import Path
import sys
import types
import unittest

from engine.recurrence import Profile, Schedule, next_departures

# Import only the pure calendar modules, not Home Assistant's integration entry.
package = types.ModuleType("_vcs_calendar_test")
package.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components" / "vehicle_climate_scheduler")]
sys.modules[package.__name__] = package
calendars = importlib.import_module(package.__name__ + ".holiday_calendars")
legacy = importlib.import_module(package.__name__ + ".holidays_no")

class HolidayCalendarTests(unittest.TestCase):
    def test_norway_legacy_unchanged(self):
        no = calendars.load_calendar("NO")
        for year in (2026, 2027, 2028, 2031):
            self.assertEqual({(date.fromisoformat(row["date"]), row["id"]) for row in no.rows(year)},
                             set(legacy.holidays_for_year(year)))
        self.assertEqual(no.holidays(date(2027, 5, 17)), {"constitution_day", "whit_monday"})

    def test_all_generated_jurisdictions_and_range(self):
        for key in calendars.COUNTRIES:
            if key == "NO":
                continue
            with self.subTest(key=key):
                cal = calendars.load_calendar(key)
                self.assertEqual((cal.first_year, cal.last_year), (2020, 2100))
                for year in (2020, 2027, 2050, 2100):
                    self.assertTrue(cal.rows(year))
                    for row in cal.rows(year):
                        self.assertTrue(row["id"].startswith(key + ":"))
                        self.assertIn(row["id"], cal.ids)
                        self.assertIn(row["id"], cal.holidays(date.fromisoformat(row["date"])))
                self.assertFalse(cal.available(2101))
                self.assertEqual(cal.rows(2101), ())
                self.assertEqual(cal.holidays(date(2101, 1, 2)), {key + ":calendar_unavailable"})

    def test_distinct_countries_and_date_boundaries(self):
        no = calendars.load_calendar("NO")
        de = calendars.load_calendar("DE")
        self.assertEqual(no.holidays(date(2027, 5, 17)), {"constitution_day", "whit_monday"})
        self.assertEqual(de.holidays(date(2027, 5, 17)), {"DE:pentecost_monday"})
        self.assertEqual(de.holidays(date(2027, 10, 3)), {"DE:german_unity_day"})
        self.assertFalse(no.holidays(date(2027, 10, 3)))
        dk = calendars.load_calendar("DK")
        self.assertIn("DK:great_prayer_day", dk.holidays(date(2023, 5, 5)))
        self.assertNotIn("DK:great_prayer_day", dk.holidays(date(2024, 4, 26)))
        se = calendars.load_calendar("SE")
        self.assertIn("SE:midsummer_day", se.holidays(date(2027, 6, 26)))

    def test_observed_and_regional_uk(self):
        # Representative dates cross-checked against gov.uk/bank-holidays.
        eng = calendars.load_calendar("GB-ENG")
        sct = calendars.load_calendar("GB-SCT")
        self.assertEqual(eng.holidays(date(2027, 3, 29)), {"GB-ENG:easter_monday"})
        self.assertFalse(sct.holidays(date(2027, 3, 29)))
        self.assertEqual(eng.holidays(date(2027, 12, 25)), {"GB-ENG:christmas_day"})
        self.assertEqual(eng.holidays(date(2027, 12, 27)), {"GB-ENG:christmas_day"})
        self.assertTrue(next(r for r in eng.rows(2027) if r["date"] == "2027-12-27")["observed"])
        self.assertEqual(eng.holidays(date(2027, 12, 28)), {"GB-ENG:boxing_day"})

    def test_us_observed_across_year(self):
        # Representative substitute days cross-checked against OPM.
        us = calendars.load_calendar("US")
        self.assertIn("US:juneteenth_national_independence_day", us.holidays(date(2027, 6, 18)))
        self.assertIn("US:new_years_day", us.holidays(date(2027, 12, 31)))
        self.assertIn("US:new_years_day", us.holidays(date(2028, 1, 1)))

    def test_foreign_exception_cannot_bypass_local_holiday(self):
        de = calendars.load_calendar("DE")
        p = Profile("A", "Europe/Oslo", frozenset({"constitution_day", "NO:whit_monday"}))
        s = Schedule("A", "work", date(2027, 5, 17), time(8), weekdays=frozenset(range(1, 8)),
                     holiday_policy="skip_except_selected", allowed_holidays=frozenset({"whit_monday"}))
        result = next_departures(p, (s,), datetime(2027, 5, 16, 23, tzinfo=timezone.utc), de.holidays)
        self.assertEqual(result[0].original_date, date(2027, 5, 18))

    def test_invalid_jurisdiction(self):
        with self.assertRaises(ValueError):
            calendars.load_calendar("../NO")
