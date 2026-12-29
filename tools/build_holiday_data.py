"""Rebuild VCS's offline international public-holiday calendars.

Run with holidays==0.111 (build-time only). Generated dates are projections
under the provider's current rules, not a guarantee of future legislation.
"""
from pathlib import Path
import argparse
import json
import re
import unicodedata
import holidays

VERSION = "0.111"
FIRST_YEAR, LAST_YEAR = 2020, 2100
JURISDICTIONS = {
    "DK": ("DK", None, "da", "da"),
    "SE": ("SE", None, "sv", "sv"),
    "DE": ("DE", None, "de", "de"),
    "FR": ("FR", None, "fr", "fr"),
    "ES": ("ES", None, "es", "es"),
    "IT": ("IT", None, "it_IT", "it"),
    "GB-ENG": ("GB", "ENG", "en_GB", "en"),
    "GB-WLS": ("GB", "WLS", "en_GB", "en"),
    "GB-SCT": ("GB", "SCT", "en_GB", "en"),
    "GB-NIR": ("GB", "NIR", "en_GB", "en"),
    "US": ("US", None, "en_US", "en"),
}
ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "vehicle_climate_scheduler" / "holiday_data"

def name_parts(name):
    observed = name.endswith(" (observed)")
    return (name.removesuffix(" (observed)") if observed else name), observed

def identity(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", plain.replace("'", "")).strip("_")

def generate(key, country, region, native, language):
    kwargs = dict(subdiv=region, years=range(FIRST_YEAR, LAST_YEAR+1), observed=True, categories="public", expand=False)
    calendar = holidays.country_holidays(country, language="en_US", **kwargs)
    local = holidays.country_holidays(country, language=native, **kwargs)
    names = {}
    rows = {str(y): [] for y in range(FIRST_YEAR, LAST_YEAR+1)}
    for day in sorted(calendar):
        if not FIRST_YEAR <= day.year <= LAST_YEAR:
            continue
        english = calendar.get_list(day)
        localized = local.get_list(day)
        for name in english:
            base, observed = name_parts(name)
            slug = identity(base)
            if not slug:
                raise ValueError(f"Empty identity: {key} {name}")
            labels = names.setdefault(slug, {"en": base})
            if labels["en"] != base:
                raise ValueError(f"Identity collision: {key} {base} {labels['en']}")
            if language != "en" and len(english) == len(localized) == 1 and not observed:
                translated = localized[0]
                # A translation may vary by year; don't silently overwrite one.
                if language not in labels:
                    labels[language] = translated
            rows[str(day.year)].append(f"{day:%m%d}:{slug}" + (":o" if observed else ""))
    if any(not dates for dates in rows.values()):
        raise ValueError(f"Incomplete data range: {key}")
    # A single line per year makes annual changes reviewable.
    body = {"source_version": VERSION, "jurisdiction": key, "first_year": FIRST_YEAR, "last_year": LAST_YEAR,
            "labels": dict(sorted(names.items())), "years": rows}
    years = body.pop("years")
    header = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))[:-1]
    lines = [f'"{year}":'+json.dumps(entries, separators=(",", ":")) for year, entries in years.items()]
    return header+',\n"years":{\n'+",\n".join(lines)+"\n}}\n"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if holidays.__version__ != VERSION:
        raise SystemExit(f"Install holidays=={VERSION} to generate calendars")
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, args_ in JURISDICTIONS.items():
        expected = generate(key, *args_)
        path = ROOT / f"{key}.json"
        if args.check:
            if path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Calendar data is stale: {key}")
        else:
            path.write_text(expected, encoding="utf-8")

if __name__ == "__main__":
    main()
