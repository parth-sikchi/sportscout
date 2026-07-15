import requests
import json
import os
import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import FOOTBALL_API_KEY

from datetime import datetime, timezone, timedelta

from config import FOOTBALL_API_KEY

IST = timezone(timedelta(hours=5, minutes=30))

BASE_URL = "https://api.football-data.org/v4"

HEADERS = {
    "X-Auth-Token": FOOTBALL_API_KEY
}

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


def parse_ist(utc):
    dt = datetime.strptime(
        utc,
        "%Y-%m-%dT%H:%M:%SZ"
    )

    return dt.replace(
        tzinfo=timezone.utc
    ).astimezone(IST)


def make_event(match):

    home = match["homeTeam"].get("name") or "TBD"
    away = match["awayTeam"].get("name") or "TBD"

    return {
        "sport": "Football",
        "competition": match["competition"]["name"],
        "title": f"{home} vs {away}",
        "type": "Match",
        "start_time": parse_ist(match["utcDate"]).isoformat(),
        "location": match.get("venue") or "Unknown Venue",
        "status": match["status"]
    }


events = []

today = datetime.now().date()
end = today + timedelta(days=30)

for code in COMPETITIONS:

    try:

        response = requests.get(
            f"{BASE_URL}/competitions/{code}/matches",
            headers=HEADERS,
            params={
                "dateFrom": today.isoformat(),
                "dateTo": end.isoformat()
            },
            timeout=10
        )

        response.raise_for_status()

        matches = response.json()["matches"]

        for match in matches:
            events.append(make_event(match))

    except Exception as e:
        print(f"Skipping {COMPETITIONS[code]} : {e}")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

DATA_DIR.mkdir(exist_ok=True)

with open(DATA_DIR / "football.json", "w", encoding="utf-8") as f:
    json.dump(events, f, indent=4)

print(f"Saved {len(events)} football events.")