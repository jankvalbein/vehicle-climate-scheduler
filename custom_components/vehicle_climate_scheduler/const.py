DOMAIN = "vehicle_climate_scheduler"

VERSION = "0.1.19"


def profile_ready_signal(entry_id: str) -> str:
    """Signal that a profile's calendar is ready for dependent entities."""
    return f"{DOMAIN}_{entry_id}_profile_ready"
