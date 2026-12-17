"""Reading and writing the offline snapshot in ``data/``.

Each sport has one file, ``data/<key>.json``:

    {
      "sport": "Formula 1",
      "source": "jolpica",
      "fetched_at": "2026-12-17T12:00:00+00:00",
      "events": [ ...normalized events... ]
    }
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from core.event import InvalidEvent, parse_time, validate_event

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def save_events(key, sport, source, events):
    """Validate and write one sport's events, replacing the old file."""
    seen = set()
    for event in events:
        validate_event(event)
        if event["id"] in seen:
            raise InvalidEvent(f"duplicate id {event['id']}")
        seen.add(event["id"])

    events = sorted(events, key=lambda e: e["start_time"])

    payload = {
        "sport": sport,
        "source": source,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "events": events,
    }

    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / f"{key}.json"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


def load_snapshots(data_dir=DATA_DIR):
    """Return every sport file in ``data_dir`` as a dict, keyed by file stem."""
    snapshots = {}
    for path in sorted(Path(data_dir).glob("*.json")):
        snapshots[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return snapshots


def load_events(data_dir=DATA_DIR):
    """Load, validate and merge all events, sorted by start time.

    ``start_time`` and ``estimated_end`` come back as aware UTC datetimes.
    An invalid event is skipped with a warning instead of hiding every
    other sport.
    """
    events = []
    for key, snapshot in load_snapshots(data_dir).items():
        for event in snapshot.get("events", []):
            try:
                validate_event(event)
            except InvalidEvent as e:
                print(f"Skipping invalid event in {key}.json: {e}")
                continue

            event = dict(event)
            event["start_time"] = parse_time(event["start_time"])
            if "estimated_end" in event:
                event["estimated_end"] = parse_time(event["estimated_end"])
            events.append(event)

    events.sort(key=lambda e: e["start_time"])
    return events
