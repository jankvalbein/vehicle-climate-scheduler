"""Validate locale keys, formatting placeholders and bundled card resource."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "vehicle_climate_scheduler"
CARD = COMPONENT / "vehicle-climate-scheduler-card.js"
FRONTEND = ROOT / "frontend_translations"


def load_catalogs(directory):
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in directory.glob("*.json")}


def flatten(value, prefix=""):
    if not isinstance(value, dict):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid string: {prefix}")
        return {prefix: value}
    result = {}
    for key, item in value.items():
        result.update(flatten(item, f"{prefix}.{key}" if prefix else key))
    return result


def placeholders(value):
    return sorted(re.findall(r"\{([a-zA-Z0-9_]+)\}", value))


class LocalizationTest(unittest.TestCase):
    def assert_catalog_parity(self, catalogs):
        baseline = flatten(catalogs["en"])
        for language, catalog in catalogs.items():
            with self.subTest(language=language):
                flat = flatten(catalog)
                self.assertEqual(set(baseline), set(flat))
                for key, text in flat.items():
                    self.assertEqual(placeholders(text), placeholders(baseline[key]), key)

    def test_native_catalog_keys_and_parameters(self):
        self.assert_catalog_parity(load_catalogs(COMPONENT / "translations"))

    def test_frontend_catalog_keys_and_parameters(self):
        catalogs = load_catalogs(FRONTEND)
        self.assert_catalog_parity(catalogs)
        self.assertEqual(set(catalogs), set(load_catalogs(COMPONENT / "translations")))
        text = CARD.read_text(encoding="utf-8")
        body = text.split("// END GENERATED VCS MESSAGES", 1)[1]
        used = set(re.findall(r'\bt\("([a-z0-9_]+)"', body))
        self.assertTrue(used)
        self.assertFalse(used - set(catalogs["en"]))

    def test_generated_card_matches_source(self):
        subprocess.run([sys.executable, str(ROOT / "tools" / "sync_frontend_locales.py"), "--check"], check=True)

    def test_native_calendar_leg_labels_match_frontend(self):
        from importlib.util import spec_from_file_location, module_from_spec
        spec = spec_from_file_location("vcs_localization", COMPONENT / "localization.py")
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        catalogs = load_catalogs(FRONTEND)
        self.assertEqual(set(module.LEG_LABELS), set(catalogs))
        for language, catalog in catalogs.items():
            for leg in ("outbound", "return"):
                self.assertEqual(module.leg_label(language, leg), catalog[leg])
        self.assertEqual(module.leg_label("NN_no", "outbound"), catalogs["nb"]["outbound"])
        self.assertEqual(module.leg_label("nl-NL", "return"), catalogs["en"]["return"])
