import unittest
from dataclasses import replace
from datetime import date, datetime, time, timezone
from engine.recurrence import Profile, Schedule, next_departures

class RecurrenceTests(unittest.TestCase):
    def setUp(self):
        self.p = Profile('A', 'Europe/Oslo')
        self.s = Schedule('A','work',date(2027,5,17),time(7,30),weekdays=frozenset({1}))
        self.now = datetime(2027,5,16,tzinfo=timezone.utc)
        self.h = lambda d: frozenset({'constitution_day','whit_monday'}) if d == date(2027,5,17) else frozenset()
    def query(self, s=None, p=None):
        return next_departures(p or self.p,(s or self.s,),self.now,self.h)
    def test_preloaded_zone_avoids_sync_lookup_and_must_match(self):
        from unittest.mock import patch
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(self.p.timezone_name)
        wrong = ZoneInfo("UTC")
        expected = self.query()
        with patch("engine.recurrence.ZoneInfo", side_effect=AssertionError("unexpected sync lookup")):
            self.assertEqual(next_departures(self.p,(self.s,),self.now,self.h,zone=zone), expected)
            with self.assertRaisesRegex(ValueError, "Timezone does not match profile"):
                next_departures(self.p,(self.s,),self.now,self.h,zone=wrong)

    def test_default_skip(self):
        self.assertEqual(self.query()[0].original_date,date(2027,5,24))
    def test_both_required(self):
        s=replace(self.s,holiday_policy='skip_except_selected',allowed_holidays=frozenset({'constitution_day'}))
        self.assertEqual(self.query(s)[0].original_date,date(2027,5,24))
        self.assertEqual(self.query(s,replace(self.p,ignored_holidays=frozenset({'whit_monday'})))[0].original_date,date(2027,5,17))
    def test_one_off(self):
        self.assertEqual(self.query(replace(self.s,weekdays=None))[0].original_date,date(2027,5,17))
    def test_end_inclusive(self):
        self.assertEqual(len(self.query(replace(self.s,end_date=date(2027,5,24)))),1)
    def test_cancel(self):
        self.assertEqual(self.query(replace(self.s,cancelled_dates=frozenset({date(2027,5,24)})))[0].original_date,date(2027,5,31))
    def test_isolation(self):
        for vehicle in ('B','C'):
            with self.assertRaises(ValueError): self.query(replace(self.s,vehicle_id=vehicle))
            result=self.query(replace(self.s,vehicle_id=vehicle),Profile(vehicle,'Europe/Oslo'))
            self.assertTrue(all(o.vehicle_id==vehicle for o in result))
            self.assertNotEqual(result[0].key,self.query()[0].key)
    def test_disabled(self):
        self.assertEqual(self.query(replace(self.s,enabled=False)),())
    def test_dst_gap(self):
        s=replace(self.s,start_date=date(2027,3,28),departure_time=time(2,30),weekdays=None)
        self.assertEqual(next_departures(self.p,(s,),datetime(2027,3,27,tzinfo=timezone.utc),self.h),())
    def test_dst_fold(self):
        s=replace(self.s,start_date=date(2027,10,31),departure_time=time(2,30),weekdays=None)
        o=next_departures(self.p,(s,),datetime(2027,10,30,tzinfo=timezone.utc),self.h)[0]
        self.assertEqual(o.departure.hour,0)
    def test_limit(self):
        self.assertEqual(len(self.query()),5)

    def test_pause_inclusive_and_automatic_resume(self):
        s=replace(self.s,paused_from=date(2027,5,17),paused_until=date(2027,5,31))
        self.assertEqual(self.query(s)[0].original_date,date(2027,6,7))
    def test_cancel_survives_pause_and_resume(self):
        s=replace(self.s,cancelled_dates=frozenset({date(2027,5,24)}),
                  paused_from=date(2027,5,17),paused_until=date(2027,5,31))
        self.assertEqual(self.query(s)[0].original_date,date(2027,6,7))
        self.assertEqual(self.query(replace(s,paused_from=None,paused_until=None))[0].original_date,date(2027,5,31))
    def test_disable_does_not_clear_pause(self):
        s=replace(self.s,enabled=False,paused_from=date(2027,5,17),paused_until=date(2027,5,31))
        self.assertEqual(self.query(s),())
        self.assertEqual(self.query(replace(s,enabled=True))[0].original_date,date(2027,6,7))
    def test_invalid_pause_intervals(self):
        for start,end in [(None,date(2027,5,31)),(date(2027,5,31),None),(date(2027,5,31),date(2027,5,17))]:
            with self.assertRaises(ValueError):
                replace(self.s,paused_from=start,paused_until=end)

if __name__=='__main__': unittest.main()
