"""Football fixtures from football-data.org (free tier)."""

from datetime import date, timedelta

import requests

try:
    from updaters import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401

from core.event import make_event, parse_time
from core.settings import get_key
from core.storage import save_events

KEY = "football"
SPORT = "Football"
SOURCE = "football-data"
API_KEY_NAME = "FOOTBALL_API_KEY"
BASE_URL = "https://api.football-data.org/v4"
DAYS_AHEAD = 30

COMPETITIONS = {
    "PL": "Premier League",
    "CL": "UEFA Champions League",
    "PD": "La Liga",
    "SA": "Serie A",
    "BL1": "Bundesliga",
    "FL1": "Ligue 1",
    "WC": "FIFA World Cup",
    "EC": "UEFA European Championship",
}

STATUS_MAP = {
    "SCHEDULED": "scheduled",
    "TIMED": "scheduled",
    "IN_PLAY": "live",
    "PAUSED": "live",
    "LIVE": "live",
    "FINISHED": "finished",
    "AWARDED": "finished",
    "POSTPONED": "postponed",
    "SUSPENDED": "postponed",
    "CANCELLED": "cancelled",
}


def match_event(match):
    home = match["homeTeam"].get("name") or "TBD"
    away = match["awayTeam"].get("name") or "TBD"
    stage = match.get("stage")
    if stage == "REGULAR_SEASON" and match.get("matchday"):
        stage = f"Matchday {match['matchday']}"
    elif stage:
        stage = stage.replace("_", " ").title()

    return make_event(
        sport=SPORT,
        competition=match["competition"]["name"],
        title=f"{home} vs {away}",
        type="Match",
        start_time=parse_time(match["utcDate"]),
        source=SOURCE,
        source_id=str(match["id"]),
        stage=stage or None,
        venue=match.get("venue"),
        status=STATUS_MAP.get(match["status"], "scheduled"),
        status_detail=match["status"],
    )


def fetch():
    api_key = get_key(API_KEY_NAME)
    if not api_key:
        raise RuntimeError(f"{API_KEY_NAME} is not set (add it to .env)")

    today = date.today()
    params = {
        "dateFrom": today.isoformat(),
        "dateTo": (today + timedelta(days=DAYS_AHEAD)).isoformat(),
    }

    events = []
    for code, name in COMPETITIONS.items():
        try:
            response = requests.get(
                f"{BASE_URL}/competitions/{code}/matches",
                headers={"X-Auth-Token": api_key},
                params=params,
                timeout=15,
            )
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"  Skipping {name}: {e}")
            continue

        events.extend(match_event(m) for m in response.json()["matches"])
    return events


def update():
    events = fetch()
    save_events(KEY, SPORT, SOURCE, events)
    return events


if __name__ == "__main__":
    print(f"Saved {len(update())} football events.")
