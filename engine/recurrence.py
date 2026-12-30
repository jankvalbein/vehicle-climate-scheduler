"""Pure recurrence engine; no Home Assistant or actuator dependencies."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Callable, Literal
from zoneinfo import ZoneInfo

UTC = timezone.utc
HolidayLookup = Callable[[date], frozenset[str]]

VacationScope = Literal['outside', 'always', 'vacation_only']

@dataclass(frozen=True)
class VacationPeriod:
    vacation_id: str
    name: str
    start_date: date
    end_date: date

    def __post_init__(self):
        if not self.vacation_id or not self.name.strip() or self.end_date < self.start_date:
            raise ValueError('Invalid vacation period')

@dataclass(frozen=True)
class Profile:
    vehicle_id: str
    timezone_name: str
    ignored_holidays: frozenset[str] = frozenset()
    vacations: tuple[VacationPeriod, ...] = ()

    def __post_init__(self):
        if len({v.vacation_id for v in self.vacations}) != len(self.vacations):
            raise ValueError('Duplicate vacation identity')

@dataclass(frozen=True)
class Schedule:
    vehicle_id: str
    schedule_id: str
    start_date: date
    departure_time: time
    temperature: float = 21.0
    minutes: int = 30
    weekdays: frozenset[int] | None = None
    end_date: date | None = None
    enabled: bool = True
    holiday_policy: Literal['skip_all', 'include_all', 'skip_except_selected'] = 'skip_all'
    allowed_holidays: frozenset[str] = frozenset()
    cancelled_dates: frozenset[date] = frozenset()
    paused_from: date | None = None
    paused_until: date | None = None
    return_time: time | None = None
    return_day_offset: int = 0
    cancelled_outbound_dates: frozenset[date] = frozenset()
    cancelled_return_dates: frozenset[date] = frozenset()
    vacation_scope: VacationScope = 'outside'
    vacation_id: str | None = None

    def __post_init__(self):
        if self.vacation_scope not in ('outside', 'always', 'vacation_only'):
            raise ValueError('Invalid vacation scope')
        if (self.vacation_scope == 'vacation_only') != bool(self.vacation_id):
            raise ValueError('Invalid vacation reference')
        if type(self.return_day_offset) is not int or self.return_day_offset not in (0, 1):
            raise ValueError('Invalid return day offset')
        if self.return_time is None:
            if self.return_day_offset or self.cancelled_outbound_dates or self.cancelled_return_dates:
                raise ValueError('Return options require a return departure')
        elif self.return_time.tzinfo is not None or (self.return_day_offset == 0 and self.return_time <= self.departure_time):
            raise ValueError('Return must depart after outbound in local time')
        if not self.vehicle_id or not self.schedule_id or self.minutes <= 0:
            raise ValueError('Invalid identity or duration')
        if self.departure_time.tzinfo is not None or self.end_date is not None and self.end_date < self.start_date:
            raise ValueError('Invalid local time or date range')
        if self.weekdays is not None and (not self.weekdays or not self.weekdays <= set(range(1, 8))):
            raise ValueError('Invalid weekdays')
        if (self.paused_from is None) != (self.paused_until is None) or (self.paused_from is not None and self.paused_until < self.paused_from):
            raise ValueError('Invalid pause interval')
        if self.holiday_policy not in ('skip_all', 'include_all', 'skip_except_selected'):
            raise ValueError('Invalid holiday policy')

def vacation_permits(profile: Profile, scope: VacationScope, vacation_id: str | None, day: date) -> bool:
    """Decide each leg by its actual local departure day; missing selected period fails closed."""
    active = {v.vacation_id for v in profile.vacations if v.start_date <= day <= v.end_date}
    if scope == 'always':
        return True
    if scope == 'outside':
        return not active
    return scope == 'vacation_only' and vacation_id in active


@dataclass(frozen=True)
class Occurrence:
    vehicle_id: str
    schedule_id: str
    original_date: date
    departure: datetime
    start: datetime
    temperature: float
    leg: Literal['outbound', 'return'] = 'outbound'

    @property
    def key(self):
        # Keep the existing key for outbound/legacy occurrences across upgrades.
        base = self.vehicle_id, self.schedule_id, self.original_date
        return base if self.leg == 'outbound' else (*base, 'return')

def next_departures(profile: Profile, schedules: tuple[Schedule, ...], after: datetime,
                    holidays: HolidayLookup, limit: int = 5, horizon_days: int = 3660,
                    include_vacation_suppressed: bool = False, *,
                    zone: ZoneInfo | None = None) -> tuple[Occurrence, ...]:
    """Return future departures in UTC. Skip DST gaps; use first fold. Bounded search."""
    if after.utcoffset() is None or limit < 1 or horizon_days < 1:
        raise ValueError('Invalid query')
    if any(s.vehicle_id != profile.vehicle_id for s in schedules):
        raise ValueError('Cross-profile schedule')
    if len({s.schedule_id for s in schedules}) != len(schedules):
        raise ValueError('Duplicate schedule identity')
    # HA callers provide the async-resolved zone. Standalone synchronous
    # callers may still construct it here.
    if zone is None:
        zone = ZoneInfo(profile.timezone_name)
    elif zone.key != profile.timezone_name:
        raise ValueError("Timezone does not match profile")
    after = after.astimezone(UTC)
    first = after.astimezone(zone).date()
    last = first + timedelta(days=horizon_days)
    result = []
    for s in schedules:
        if not s.enabled:
            continue
        # Recurrence, pause, whole-activity cancellation and holiday policy use
        # the outbound date as the shared occurrence anchor, even overnight.
        # Enumerate each leg separately so an overnight return cannot obscure
        # a nearer outbound departure when the caller requests a small limit.
        legs = [('outbound', s.departure_time, 0, s.cancelled_outbound_dates)]
        if s.return_time is not None:
            legs.append(('return', s.return_time, s.return_day_offset, s.cancelled_return_dates))
        for leg, clock, offset, cancelled in legs:
            shift = timedelta(days=offset)
            day = max(first - shift, s.start_date)
            end = min(last - shift, s.end_date or last, s.start_date if s.weekdays is None else last)
            count = 0
            while day <= end and count < limit:
                if (s.paused_from is None or not s.paused_from <= day <= s.paused_until) and day not in s.cancelled_dates and day not in cancelled and (s.weekdays is None or day.isoweekday() in s.weekdays):
                    local = datetime.combine(day + shift, clock, zone)
                    departure = local.astimezone(UTC)
                    valid = departure.astimezone(zone).replace(tzinfo=None) == local.replace(tzinfo=None)
                    if valid and departure > after and (include_vacation_suppressed or
                            vacation_permits(profile, s.vacation_scope, s.vacation_id, day + shift)):
                        effective = (holidays(day) - profile.ignored_holidays) if s.weekdays is not None and s.holiday_policy != 'include_all' else frozenset()
                        if not effective or s.holiday_policy == 'skip_except_selected' and effective <= s.allowed_holidays:
                            result.append(Occurrence(profile.vehicle_id, s.schedule_id, day, departure, departure - timedelta(minutes=s.minutes), s.temperature, leg))
                            count += 1
                day += timedelta(days=1)
    return tuple(sorted(result, key=lambda o: (o.departure, o.schedule_id, o.leg))[:limit])
