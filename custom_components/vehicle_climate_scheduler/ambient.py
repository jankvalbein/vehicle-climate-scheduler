"""Provider-independent ambient temperature policy (no I/O)."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class AmbientDecision:
    permitted: bool
    reason: str
    ambient_celsius: float | None = None
    difference_celsius: float | None = None

def as_celsius(value, unit):
    """Reject missing, non-finite and unrecognized temperature observations."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not isfinite(number):
        return None
    if unit == "°F":
        number = (number - 32) * 5 / 9
    elif unit != "°C":
        return None
    return number if isfinite(number) and -100 <= number <= 100 else None

def evaluate_ambient(*, enabled, override, target_celsius, tolerance_celsius,
                     observation=None, unit=None, source_valid=False):
    """Temperature permission only; never grants physical authorization."""
    if not enabled:
        return AmbientDecision(True, "ambient_disabled")
    if override:
        return AmbientDecision(True, "ambient_override")
    ambient = as_celsius(observation, unit) if source_valid else None
    if ambient is None:
        return AmbientDecision(False, "ambient_unavailable")
    try:
        if isinstance(target_celsius, bool) or isinstance(tolerance_celsius, bool):
            raise ValueError
        target = float(target_celsius)
        tolerance = float(tolerance_celsius)
        if not isfinite(target) or not isfinite(tolerance) or not 0 <= tolerance <= 30:
            raise ValueError
    except (TypeError, ValueError, OverflowError):
        return AmbientDecision(False, "ambient_invalid_policy", ambient)
    difference = abs(target - ambient)
    if not isfinite(difference):
        return AmbientDecision(False, "ambient_invalid_policy", ambient)
    needed = difference > tolerance
    return AmbientDecision(needed, "ambient_needed" if needed else "ambient_within_tolerance",
                           ambient, difference)
