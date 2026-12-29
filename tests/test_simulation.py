import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

spec = spec_from_file_location("simulation", Path(__file__).resolve().parents[1] / "custom_components/vehicle_climate_scheduler/simulation.py")
simulation = module_from_spec(spec)
spec.loader.exec_module(simulation)

class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2027, 1, 4, 12, tzinfo=timezone.utc)
        self.event = SimpleNamespace(uid="A:1", start=self.now+timedelta(minutes=10), recurrence_id=None, summary="Work")
        self.config = {"A:1":{"minutes":10,"temperature":21}}
    def run_due(self, vehicle="A", now=None, armed=None, journal=None):
        return simulation.due_records(vehicle,[self.event],self.config,now or self.now,armed or self.now-timedelta(hours=1),journal or {})
    def test_due(self):
        self.assertEqual(self.run_due()[0]["vehicle_id"], "A")
    def test_wrong_vehicle(self):
        for vehicle in ("B","C"):
            with self.assertRaises(ValueError):
                self.run_due(vehicle=vehicle)
    def test_no_duplicate(self):
        row=self.run_due()[0]
        self.assertEqual(self.run_due(journal={row["key"]:row}),[])
    def test_no_past(self):
        self.assertEqual(self.run_due(now=self.event.start),[])
    def test_catch_up_after_arm(self):
        self.assertEqual(len(self.run_due(now=self.now+timedelta(minutes=1),armed=self.now+timedelta(seconds=1))),1)
    def test_future_arm(self):
        self.assertEqual(self.run_due(armed=self.now+timedelta(seconds=1)),[])
    def test_not_yet_due(self):
        self.assertEqual(self.run_due(now=self.now-timedelta(seconds=1)),[])

    def test_overlap_earliest_departure_wins(self):
        later = SimpleNamespace(uid="A:2", start=self.now+timedelta(minutes=15), recurrence_id=None, summary="Later")
        settings = dict(self.config, **{"A:2":{"minutes":20,"temperature":19}})
        rows = simulation.due_records("A",[later,self.event],settings,self.now,self.now-timedelta(hours=1),{})
        self.assertEqual([r["status"] for r in rows],["simulated","skipped_conflict"])
        self.assertEqual(rows[0]["temperature"],21)

    def test_existing_run_not_preempted(self):
        row = self.run_due()[0]
        other = SimpleNamespace(uid="A:2",start=self.now+timedelta(minutes=5),recurrence_id=None,summary="Earlier")
        rows = simulation.due_records("A",[other],{"A:2":{"minutes":10}},self.now,self.now,{row["key"]:row})
        self.assertEqual(rows[0]["status"],"skipped_conflict")

    def test_independent_profiles(self):
        for vehicle in ("A","B","C"):
            event = SimpleNamespace(uid=vehicle+":1",start=self.event.start,recurrence_id=None,summary="Work")
            rows = simulation.due_records(vehicle,[event],{event.uid:{"minutes":10}},self.now,self.now,{})
            self.assertEqual([(r["vehicle_id"],r["status"]) for r in rows],[(vehicle,"simulated")])

    def test_disabled_event(self):
        rows = simulation.due_records("A",[self.event],{"A:1":{"minutes":10,"enabled":False}},self.now,self.now,{})
        self.assertEqual(rows,[])

    def test_foreign_journal_rejected(self):
        row = dict(self.run_due()[0],vehicle_id="B")
        with self.assertRaises(ValueError):
            self.run_due(journal={row["key"]:row})

    def test_display_metadata_does_not_change_occurrence_key(self):
        self.config["A:1"].update(summary="User title", return_time="20:15")
        self.event.recurrence_id="2027-01-04|return"
        self.event.summary="User title · Retur"
        row=self.run_due()[0]
        self.assertEqual(row["key"], "A:1|2027-01-04|return")
        self.assertEqual((row["activity_summary"],row["leg"]), ("User title","return"))
        self.assertEqual(row["summary"], "User title · Retur")
