"""Offline, jurisdiction-specific public-holiday calendars.

Norway retains the legacy algorithm and identifiers. Other jurisdictions use
versioned, generated data and namespaced identifiers independent of UI language.
"""
from datetime import date
from functools import lru_cache
import json
from pathlib import Path

from .holidays_no import holidays_for_year as norwegian_year, norwegian_holidays

COUNTRIES = {
    "NO": "Norge / Norway",
    "DK": "Danmark",
    "SE": "Sverige",
    "DE": "Deutschland (national)",
    "FR": "France (national)",
    "ES": "España (national)",
    "IT": "Italia (national)",
    "GB-ENG": "United Kingdom – England",
    "GB-WLS": "United Kingdom – Wales",
    "GB-SCT": "United Kingdom – Scotland",
    "GB-NIR": "United Kingdom – Northern Ireland",
    "US": "United States (federal)",
}

class HolidayCalendar:
    def __init__(self, jurisdiction, data=None):
        self.jurisdiction = jurisdiction
        self.data = data
        if data is None:
            self.ids = frozenset(identity for _, identity in norwegian_year(2027))
            self.first_year, self.last_year = 1900, 2200
        else:
            self.first_year, self.last_year = data["first_year"], data["last_year"]
            self.ids = frozenset(self.qualify(slug) for slug in data["labels"])

    def qualify(self, slug):
        return f"{self.jurisdiction}:{slug}"

    def available(self, year):
        return self.jurisdiction == "NO" or self.first_year <= year <= self.last_year

    @lru_cache(maxsize=64)
    def rows(self, year):
        if self.jurisdiction == "NO":
            return tuple({"id": identity, "date": day.isoformat(), "jurisdiction": "NO"}
                         for day, identity in sorted(norwegian_year(year)))
        if not self.available(year):
            return ()
        result = []
        for entry in self.data["years"][str(year)]:
            monthday, slug, *observed = entry.split(":")
            day = date(year, int(monthday[:2]), int(monthday[2:]))
            result.append({"id": self.qualify(slug), "date": day.isoformat(),
                           "jurisdiction": self.jurisdiction, "labels": self.data["labels"][slug],
                           "observed": bool(observed)})
        return tuple(result)

    @lru_cache(maxsize=64)
    def by_day(self, year):
        days = {}
        for row in self.rows(year):
            days.setdefault(date.fromisoformat(row["date"]), set()).add(row["id"])
        return {day: frozenset(ids) for day, ids in days.items()}

    def holidays(self, day):
        if self.jurisdiction == "NO":
            return norwegian_holidays(day)
        if not self.available(day.year):
            # An unknown calendar year must not silently become an ordinary
            # workday. Explicit include_all and one-offs retain their semantics.
            return frozenset({self.qualify("calendar_unavailable")})
        return self.by_day(day.year).get(day, frozenset())

    def catalog(self):
        if self.jurisdiction == "NO":
            return [{"id": identity, "jurisdiction": "NO"} for identity in sorted(self.ids)]
        return [{"id": self.qualify(slug), "jurisdiction": self.jurisdiction, "labels": labels}
                for slug, labels in self.data["labels"].items()]

@lru_cache(maxsize=len(COUNTRIES))
def load_calendar(jurisdiction):
    if jurisdiction not in COUNTRIES:
        raise ValueError("Unsupported holiday jurisdiction")
    if jurisdiction == "NO":
        return HolidayCalendar(jurisdiction)
    path = Path(__file__).parent / "holiday_data" / f"{jurisdiction}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["jurisdiction"] != jurisdiction or not data["labels"]:
        raise ValueError("Invalid holiday calendar data")
    return HolidayCalendar(jurisdiction, data)
