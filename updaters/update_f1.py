"""Formula 1 sessions from the Jolpica (Ergast-compatible) API."""

import requests

try:
    from updaters import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401

from datetime import datetime, timezone

from core.event import make_event, parse_time
from core.storage import save_events

KEY = "f1"
SPORT = "Formula 1"
SOURCE = "jolpica"
URL = "https://api.jolpi.ca/ergast/f1/{year}/races/"

# Ergast session keys, in weekend order, and the names we store.
SESSIONS = [
    ("Qualifying", "Qualifying"),
    ("Sprint", "Sprint"),
]


def fetch_season(year):
    response = requests.get(URL.format(year=year), params={"limit": 100}, timeout=15)
    response.raise_for_status()
    return response.json()["MRData"]["RaceTable"]["Races"]


def race_events(race, now):
    sessions = []
    for api_key, name in SESSIONS:
        if api_key in race:
            sessions.append((name, race[api_key]))
    sessions.append(("Race", {"date": race["date"], "time": race.get("time")}))

    events = []
    for name, session in sessions:
        if not session.get("time"):
            continue  # time not announced yet

        start = parse_time(f"{session['date']}T{session['time']}")
        events.append(
            make_event(
                sport=SPORT,
                competition=race["raceName"],
                title=f"{race['raceName']} {name}",
                type=name,
                start_time=start,
                source=SOURCE,
                source_id=f"{race['season']}-{race['round']}-{name.lower()}",
                stage=f"Round {race['round']}",
                venue=race["Circuit"]["circuitName"],
                status="finished" if start < now else "scheduled",
            )
        )
    return events


def fetch():
    """This season and next, so the calendar doesn't go empty in winter."""
    now = datetime.now(timezone.utc)
    events = []
    for year in (now.year, now.year + 1):
        for race in fetch_season(year):
            events.extend(race_events(race, now))
    return events


def update():
    events = fetch()
    save_events(KEY, SPORT, SOURCE, events)
    return events


if __name__ == "__main__":
    print(f"Saved {len(update())} Formula 1 events.")
