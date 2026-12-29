"""Round-trip recurrence contract, isolated from Home Assistant and vehicle commands."""
import unittest
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone
from engine.recurrence import Profile, Schedule, next_departures

class RoundTripTests(unittest.TestCase):
    def setUp(self):
        self.profile = Profile('car', 'Europe/Oslo')
        self.day = date(2027, 1, 6)
        self.base = Schedule('car', 'trip', self.day, time(18, 28))
        self.trip = replace(self.base, return_time=time(20, 15))
        self.now = datetime(2027, 1, 6, 0, tzinfo=timezone.utc)

    def query(self, schedule=None, *, now=None, holidays=lambda _: frozenset(), limit=5):
        return next_departures(self.profile, (schedule or self.trip,), now or self.now, holidays, limit)

    def test_two_legs_shared_anchor_distinct_keys_and_legacy_outbound_key(self):
        outbound, back = self.query()
        self.assertEqual([outbound.leg, back.leg], ['outbound', 'return'])
        self.assertEqual(outbound.original_date, back.original_date)
        self.assertEqual(outbound.key, self.query(self.base)[0].key)
        self.assertNotEqual(outbound.key, back.key)
        self.assertEqual(back.temperature, outbound.temperature)
        self.assertEqual(back.departure.hour, 19)
        self.assertEqual(back.start.minute, 45)

    def test_independent_cancel_restore_and_whole_occurrence_cancel(self):
        outbound, back = self.query()
        cancelled = frozenset({self.day})
        self.assertEqual(self.query(replace(self.trip, cancelled_outbound_dates=cancelled)), (back,))
        self.assertEqual(self.query(replace(self.trip, cancelled_return_dates=cancelled)), (outbound,))
        self.assertEqual(self.query(replace(self.trip, cancelled_dates=cancelled)), ())
        self.assertEqual(self.query(replace(self.trip, cancelled_outbound_dates=frozenset())), (outbound, back))

    def test_series_pause_and_disable(self):
        self.assertEqual(self.query(replace(self.trip, enabled=False)), ())
        self.assertEqual(self.query(replace(self.trip, paused_from=self.day, paused_until=self.day)), ())

    def test_overnight_return_after_outbound_date_and_series_end(self):
        trip = replace(self.trip, return_time=time(1), return_day_offset=1, end_date=self.day)
        back, = self.query(trip, now=datetime(2027, 1, 7, 0, tzinfo=timezone.utc) - timedelta(minutes=30))
        self.assertEqual(back.leg, 'return')
        self.assertEqual(back.original_date, self.day)
        self.assertEqual(back.departure, datetime(2027, 1, 7, 0, tzinfo=timezone.utc))

    def test_overnight_after_local_midnight(self):
        trip = replace(self.trip, return_time=time(2), return_day_offset=1)
        back, = self.query(trip, now=datetime(2027, 1, 7, 0, tzinfo=timezone.utc))
        self.assertEqual(back.leg, 'return')
        self.assertEqual(back.original_date, self.day)

    def test_overnight_holiday_uses_shared_outbound_anchor(self):
        trip = replace(self.trip, return_time=time(2), return_day_offset=1, weekdays=frozenset({3}), end_date=self.day)
        holiday_on_return = lambda day: frozenset({'holiday'}) if day == date(2027, 1, 7) else frozenset()
        holiday_on_outbound = lambda day: frozenset({'holiday'}) if day == self.day else frozenset()
        self.assertEqual(len(self.query(trip, holidays=holiday_on_return)), 2)
        self.assertEqual(self.query(trip, holidays=holiday_on_outbound), ())

    def test_order_with_overnight_and_daily_recurrence(self):
        trip = replace(self.trip, return_time=time(23), return_day_offset=1, weekdays=frozenset(range(1, 8)))
        rows = self.query(trip, limit=3)
        self.assertEqual([row.leg for row in rows], ['outbound', 'outbound', 'return'])
        self.assertEqual(rows[2].original_date, self.day)

    def test_other_activity_interleaves(self):
        other = replace(self.base, schedule_id='other', departure_time=time(19, 0))
        rows = next_departures(self.profile, (self.trip, other), self.now, lambda _: frozenset())
        self.assertEqual([row.schedule_id for row in rows], ['trip', 'other', 'trip'])

    def test_dst_gap_for_return_does_not_suppress_valid_outbound(self):
        trip = replace(self.trip, start_date=date(2027, 3, 27), return_day_offset=1, return_time=time(2, 30))
        rows = self.query(trip, now=datetime(2027, 3, 27, tzinfo=timezone.utc))
        self.assertEqual([row.leg for row in rows], ['outbound'])

    def test_invalid_return(self):
        for changes in [{'return_time': time(18, 28)}, {'return_time': time(8)}, {'return_day_offset': 2}, {'return_time': None, 'return_day_offset': 1}, {'return_time': time(22, tzinfo=timezone.utc)}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replace(self.trip, **changes)

if __name__ == '__main__':
    unittest.main()
