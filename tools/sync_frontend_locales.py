"""Embed source localization dictionaries into the versioned dashboard module.

Run from any directory: python tools/sync_frontend_locales.py
Use --check in CI to reject stale generated data.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "frontend_translations"
CARD = ROOT / "custom_components" / "vehicle_climate_scheduler" / "vehicle-climate-scheduler-card.js"
START = "// BEGIN GENERATED VCS MESSAGES\n"
END = "\n// END GENERATED VCS MESSAGES"


def generated_source():
    dictionaries = {
        path.stem: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(SOURCE.glob("*.json"))
    }
    if "en" not in dictionaries or "nb" not in dictionaries:
        raise ValueError("English and Norwegian Bokmål catalogs are required")
    data = json.dumps(dictionaries, ensure_ascii=False, indent=2, sort_keys=True)
    original = CARD.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected exactly one generated catalog block")
    before, remainder = original.split(START)
    _, after = remainder.split(END)
    return before + START + "const VCS_MESSAGES=" + data + ";" + END + after


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = generated_source()
    if args.check:
        if expected != CARD.read_text(encoding="utf-8"):
            raise SystemExit("Generated catalog is stale; run tools/sync_frontend_locales.py")
    else:
        CARD.write_text(expected, encoding="utf-8")
