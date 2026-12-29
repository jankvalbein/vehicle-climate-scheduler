"""Pure profile-scoped simulation arbitration."""
from datetime import datetime, timedelta

def occurrence_display_metadata(event, config):
    """Record display metadata separately from the persisted occurrence identity."""
    if not config.get("return_time") or not isinstance(config.get("summary"), str):
        return {}
    return {
        "activity_summary": config["summary"],
        "leg": "return" if (event.recurrence_id or "").endswith("|return") else "outbound",
    }


def due_records(vehicle_id, events, settings, now, armed_at, recorded):
    """Earliest departure wins when idle; an accepted run is never preempted."""
    for event in events:
        if not event.uid.startswith(vehicle_id + ":") or event.uid not in settings:
            raise ValueError("Occurrence ownership mismatch")
    if any(row["vehicle_id"] != vehicle_id for row in recorded.values()):
        raise ValueError("Journal ownership mismatch")
    if armed_at > now:
        return []
    busy = any(row["status"] in ("simulated", "dispatch_pending", "script_returned", "climate_returned", "adapter_preview", "dispatch_uncertain") and datetime.fromisoformat(row["departure"]) > now for row in recorded.values())
    result = []
    for event in sorted(events, key=lambda e: (e.start, e.uid)):
        config = settings[event.uid]
        departure = event.start
        start = departure - timedelta(minutes=config.get("minutes", 30))
        key = event.uid + "|" + (event.recurrence_id or departure.isoformat())
        if config.get("enabled", True) and start <= now < departure and key not in recorded:
            result.append({"key":key,"vehicle_id":vehicle_id,"summary":event.summary,
                           "departure":departure.isoformat(),"planned_start":start.isoformat(),
                           "recorded_at":now.isoformat(),"temperature":config.get("temperature",21.0),
                           "minutes":config.get("minutes",30),"status":"skipped_conflict" if busy else "simulated",
                           **occurrence_display_metadata(event, config)})
            busy = True
    return result
