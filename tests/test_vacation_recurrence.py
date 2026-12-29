"""Vacation policy is independent of holidays and applies per local departure."""
import unittest
from dataclasses import replace
from datetime import date, datetime, time, timezone
from engine.recurrence import Profile, Schedule, VacationPeriod, next_departures

class VacationTests(unittest.TestCase):
    def setUp(self):
        self.period = VacationPeriod("summer", "Summer", date(2027, 7, 19), date(2027, 8, 15))
        self.profile = Profile("A", "Europe/Oslo", vacations=(self.period,))
        self.schedule = Schedule("A", "work", date(2027, 7, 18), time(8),
                                 weekdays=frozenset(range(1, 8)))
        self.now = datetime(2027, 7, 17, tzinfo=timezone.utc)

    def query(self, schedule=None, profile=None, **kwargs):
        return next_departures(profile or self.profile, (schedule or self.schedule,),
                               self.now, lambda day: frozenset(), **kwargs)

    def test_inclusive_and_automatic_resume(self):
        self.assertEqual([o.original_date for o in self.query(limit=3)],
                         [date(2027, 7, 18), date(2027, 8, 16), date(2027, 8, 17)])

    def test_always_only_and_removed_reference(self):
        always = replace(self.schedule, vacation_scope="always")
        self.assertEqual(self.query(always)[1].original_date, self.period.start_date)
        only = replace(self.schedule, vacation_scope="vacation_only", vacation_id="summer")
        result = self.query(only, limit=40)
        self.assertEqual(len(result), 28)
        self.assertEqual(result[0].original_date, self.period.start_date)
        self.assertEqual(result[-1].original_date, self.period.end_date)
        self.assertEqual(self.query(only, replace(self.profile, vacations=())), ())
        other = VacationPeriod("other", "Other", self.period.start_date, self.period.end_date)
        self.assertEqual(self.query(only, replace(self.profile, vacations=(other,))), ())

    def test_overnight_legs_use_own_local_day(self):
        trip = replace(self.schedule, weekdays=None, departure_time=time(22),
                       return_time=time(2), return_day_offset=1)
        self.assertEqual([o.leg for o in self.query(trip)], ["outbound"])
        only = replace(trip, vacation_scope="vacation_only", vacation_id="summer")
        self.assertEqual([o.leg for o in self.query(only)], ["return"])
        self.assertEqual([o.leg for o in self.query(trip, include_vacation_suppressed=True)],
                         ["outbound", "return"])

    def test_overlapping_periods_and_isolation(self):
        extra = VacationPeriod("extra", "Extra", date(2027, 8, 15), date(2027, 8, 17))
        self.assertEqual(self.query(profile=replace(self.profile, vacations=(self.period, extra)))[1].original_date,
                         date(2027, 8, 18))
        self.assertEqual(self.query(profile=replace(self.profile, vacations=()))[1].original_date,
                         date(2027, 7, 19))

    def test_holiday_and_cancel_not_overridden(self):
        only = replace(self.schedule, vacation_scope="vacation_only", vacation_id="summer",
                       cancelled_dates=frozenset({date(2027, 7, 20)}))
        result = next_departures(self.profile, (only,), self.now,
                                 lambda d: frozenset({"holiday"}) if d == self.period.start_date else frozenset())
        self.assertEqual(result[0].original_date, date(2027, 7, 21))

    def test_invalid_period_and_policy(self):
        with self.assertRaises(ValueError):
            VacationPeriod("x", "X", self.period.end_date, self.period.start_date)
        with self.assertRaises(ValueError):
            replace(self.profile, vacations=(self.period, self.period))
        with self.assertRaises(ValueError):
            replace(self.schedule, vacation_scope="vacation_only")
        with self.assertRaises(ValueError):
            replace(self.schedule, vacation_scope="always", vacation_id="summer")
