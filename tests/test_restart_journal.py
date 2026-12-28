import json
import unittest
from datetime import datetime, timedelta, timezone
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from types import SimpleNamespace

spec = spec_from_file_location("simulation", Path(__file__).resolve().parents[1] / "custom_components/vehicle_climate_scheduler/simulation.py")
simulation = module_from_spec(spec)
spec.loader.exec_module(simulation)


class RestartJournalTests(unittest.TestCase):
    def test_persisted_journal_prevents_replay_and_conflicts(self):
        now = datetime(2027, 1, 4, 12, tzinfo=timezone.utc)
        event = SimpleNamespace(uid="A:1", start=now + timedelta(minutes=10), recurrence_id=None, summary="Work")
        later = SimpleNamespace(uid="A:2", start=now + timedelta(minutes=15), recurrence_id=None, summary="Later")
        settings = {"A:1": {"minutes": 10}, "A:2": {"minutes": 15}}
        armed = now - timedelta(hours=1)
        rows = simulation.due_records("A", [event, later], settings, now, armed, {})
        self.assertEqual([row["status"] for row in rows], ["simulated", "skipped_conflict"])
        restored = json.loads(json.dumps({row["key"]: row for row in rows}))
        self.assertEqual(simulation.due_records("A", [event, later], settings, now + timedelta(minutes=1), armed, restored), [])
        self.assertEqual(simulation.due_records("A", [later], settings, now + timedelta(minutes=11), armed, restored), [])

    def test_uncertain_attempt_reserves_vehicle(self):
        now = datetime(2027, 1, 4, 12, tzinfo=timezone.utc)
        event = SimpleNamespace(uid="A:1", start=now + timedelta(minutes=10), recurrence_id=None, summary="Work")
        settings = {"A:1": {"minutes": 10}}
        armed = now - timedelta(hours=1)
        row = simulation.due_records("A", [event], settings, now, armed, {})[0]
        for status in ("dispatch_pending", "dispatch_uncertain", "adapter_preview"):
            with self.subTest(status=status):
                saved = dict(row, status=status)
                other = SimpleNamespace(uid="A:2", start=now + timedelta(minutes=5), recurrence_id=None, summary="Other")
                restored = json.loads(json.dumps({saved["key"]: saved}))
                result = simulation.due_records("A", [event, other], {**settings, "A:2": {"minutes": 10}}, now, armed, restored)
                self.assertEqual([item["status"] for item in result], ["skipped_conflict"])
