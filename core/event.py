"""The normalized event schema shared by every sport.

Every updater turns provider data into dicts built by ``make_event``, and
every reader checks them with ``validate_event``. Times are stored in UTC;
converting to the viewer's timezone happens only at display time.
"""

import hashlib
from datetime import datetime, timedelta, timezone

from core.durations import EVENT_METADATA

STATUSES = {"scheduled", "live", "finished", "postponed", "cancelled"}

REQUIRED_FIELDS = {
    "id": str,
    "sport": str,
    "competition": str,
    "title": str,
    "type": str,
    "start_time": str,
    "status": str,
    "source": str,
}

OPTIONAL_FIELDS = {
    "stage": str,
    "venue": str,
    "estimated_end": str,
    "status_detail": str,
}


class InvalidEvent(ValueError):
    pass


def to_utc(dt):
    """Return an aware UTC datetime. Naive input is treated as UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_time(value):
    """Parse an ISO 8601 string (``Z`` suffix allowed) into aware UTC."""
    return to_utc(datetime.fromisoformat(value.replace("Z", "+00:00")))


def estimated_duration(sport, event_type):
    """Minutes an event usually lasts, or None if unknown."""
    meta = EVENT_METADATA.get(sport, {}).get(event_type)
    return meta["estimated_duration"] if meta else None


def make_event(
    *,
    sport,
    competition,
    title,
    type,
    start_time,
    source,
    status="scheduled",
    source_id=None,
    stage=None,
    venue=None,
    status_detail=None,
):
    """Build a normalized event dict.

    ``source_id`` should be the provider's own id for the event when it has
    one, so the event keeps the same id across refreshes even if its time
    or title changes. Without it, the id is derived from the event's
    identifying fields.
    """
    start = to_utc(start_time)

    if source_id is not None:
        event_id = f"{source}:{source_id}"
    else:
        key = f"{sport}|{competition}|{title}|{type}|{start.isoformat()}"
        event_id = f"{source}:" + hashlib.sha1(key.encode()).hexdigest()[:12]

    event = {
        "id": event_id,
        "sport": sport,
        "competition": competition,
        "title": title,
        "type": type,
        "start_time": start.isoformat(),
        "status": status,
        "source": source,
    }

    minutes = estimated_duration(sport, type)
    if minutes:
        event["estimated_end"] = (start + timedelta(minutes=minutes)).isoformat()

    for name, value in (
        ("stage", stage),
        ("venue", venue),
        ("status_detail", status_detail),
    ):
        if value:
            event[name] = value

    validate_event(event)
    return event


def validate_event(event):
    """Raise InvalidEvent if ``event`` does not match the schema."""
    if not isinstance(event, dict):
        raise InvalidEvent(f"event is {type(event).__name__}, not dict")

    label = event.get("id", "<no id>")

    for name, kind in REQUIRED_FIELDS.items():
        if name not in event:
            raise InvalidEvent(f"{label}: missing '{name}'")
        if not isinstance(event[name], kind) or not event[name].strip():
            raise InvalidEvent(f"{label}: '{name}' must be a non-empty string")

    for name, kind in OPTIONAL_FIELDS.items():
        if name in event and not isinstance(event[name], kind):
            raise InvalidEvent(f"{label}: '{name}' must be a string")

    unknown = set(event) - set(REQUIRED_FIELDS) - set(OPTIONAL_FIELDS)
    if unknown:
        raise InvalidEvent(f"{label}: unknown fields {sorted(unknown)}")

    if event["status"] not in STATUSES:
        raise InvalidEvent(f"{label}: unknown status '{event['status']}'")

    for name in ("start_time", "estimated_end"):
        if name in event:
            try:
                dt = datetime.fromisoformat(event[name])
            except ValueError:
                raise InvalidEvent(f"{label}: '{name}' is not ISO 8601")
            if dt.utcoffset() != timedelta(0):
                raise InvalidEvent(f"{label}: '{name}' must be in UTC")
