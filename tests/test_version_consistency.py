"""Keep the distribution version and the dashboard handshake synchronized."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "vehicle_climate_scheduler"


class VersionConsistencyTest(unittest.TestCase):
    def test_manifest_backend_and_frontend_match(self):
        version = json.loads((COMPONENT / "manifest.json").read_text())["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        backend = (COMPONENT / "const.py").read_text()
        frontend = (COMPONENT / "vehicle-climate-scheduler-card.js").read_text()
        self.assertEqual(re.search(r'^VERSION = "([^"]+)"', backend, re.M)[1], version)
        self.assertEqual(re.search(r'^const VERSION="([^"]+)";', frontend, re.M)[1], version)

    def test_distribution_license_matches_repository(self):
        self.assertEqual((COMPONENT / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
