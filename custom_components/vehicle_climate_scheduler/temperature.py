"""Temperature validation independent of Home Assistant."""
from math import isfinite, isclose

def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)

def _aligned(value, base, step):
    return isclose((value-base)/step, round((value-base)/step), rel_tol=0, abs_tol=1e-7)

def validate_temperature(vehicle, profile, temperature):
    low, high, step = (vehicle.get(k) for k in ("min", "max", "step"))
    if not all(_number(v) for v in (low,high,temperature)) or low>high:
        raise ValueError("Vehicle temperature bounds unavailable")
    if not low<=temperature<=high:
        raise ValueError(f"Vehicle temperature must be {low:g}–{high:g} °C")
    if profile is not None:
        pmin,pmax,pstep = (profile.get(k) for k in ("min","max","step"))
        if not all(_number(v) for v in (pmin,pmax,pstep)) or pstep<=0 or not pmin<=temperature<=pmax or not _aligned(temperature,pmin,pstep):
            raise ValueError("Temperature does not fit configured vehicle profile")
    if step is None:
        if profile is None:
            raise ValueError("Vehicle does not report a temperature step; configure a profile step")
    elif not _number(step) or step<=0 or not _aligned(temperature,low,step):
        raise ValueError(f"Temperature does not fit reported vehicle step: {step}")
