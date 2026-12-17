"""Cricket matches from CricAPI.

Experimental: ``currentMatches`` returns recent and ongoing matches, not a
future fixture list. See docs/SPORT_DATA_SOURCES.md.
"""

import requests

try:
    from updaters import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401

from core.durations import EVENT_METADATA
from core.event import make_event, parse_time
from core.settings import get_key
from core.storage import save_events

KEY = "cricket"
SPORT = "Cricket"
SOURCE = "cricapi"
API_KEY_NAME = "CRICKET_API_KEY"
URL = "https://api.cricapi.com/v1/currentMatches"


def split_name(name):
    """'A vs B, 10th Match, Some Series 2026' -> (stage, competition).

    Series names can contain commas, so everything after the stage is
    the competition.
    """
    parts = [p.strip() for p in name.split(",")]
    if len(parts) >= 3:
        return parts[1], ", ".join(parts[2:])
    if len(parts) == 2:
        return None, parts[1]
    return None, name


def status_of(match):
    if match.get("matchEnded"):
        return "finished"
    if match.get("matchStarted"):
        return "live"
    return "scheduled"


def match_event(match):
    event_type = match["matchType"].upper()
    if event_type not in EVENT_METADATA[SPORT]:
        return None

    stage, competition = split_name(match["name"])
    teams = match.get("teams") or []
    title = " vs ".join(teams) if len(teams) == 2 else match["name"].split(",")[0]

    return make_event(
        sport=SPORT,
        competition=competition,
        title=title,
        type=event_type,
        start_time=parse_time(match["dateTimeGMT"]),  # GMT without offset
        source=SOURCE,
        source_id=match["id"],
        stage=stage,
        venue=match.get("venue"),
        status=status_of(match),
        status_detail=match.get("status"),
    )


def fetch():
    api_key = get_key(API_KEY_NAME)
    if not api_key:
        raise RuntimeError(f"{API_KEY_NAME} is not set (add it to .env)")

    response = requests.get(URL, params={"apikey": api_key, "offset": 0}, timeout=15)
    response.raise_for_status()

    events = []
    for match in response.json().get("data", []):
        event = match_event(match)
        if event:
            events.append(event)
    return events


def update():
    events = fetch()
    save_events(KEY, SPORT, SOURCE, events)
    return events


if __name__ == "__main__":
    print(f"Saved {len(update())} cricket events.")
