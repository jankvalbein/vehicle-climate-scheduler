"""Norwegian named public holidays, independent of translated labels."""
from datetime import date, timedelta
from functools import lru_cache

@lru_cache(maxsize=32)
def holidays_for_year(year):
    # Gregorian computus (Meeus/Jones/Butcher).
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19*a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2*e + 2*i - h - k) % 7
    m = (a + 11*h + 22*l) // 451
    month, day = divmod(h + l - 7*m + 114, 31)
    easter = date(year, month, day + 1)
    return (
        (date(year, 1, 1), "new_years_day"),
        (easter-timedelta(days=3), "maundy_thursday"),
        (easter-timedelta(days=2), "good_friday"),
        (easter, "easter_sunday"),
        (easter+timedelta(days=1), "easter_monday"),
        (date(year, 5, 1), "labour_day"),
        (date(year, 5, 17), "constitution_day"),
        (easter+timedelta(days=39), "ascension_day"),
        (easter+timedelta(days=49), "whit_sunday"),
        (easter+timedelta(days=50), "whit_monday"),
        (date(year, 12, 25), "christmas_day"),
        (date(year, 12, 26), "boxing_day"),
    )

def norwegian_holidays(day):
    return frozenset(identity for value, identity in holidays_for_year(day.year) if value == day)
