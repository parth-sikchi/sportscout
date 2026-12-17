import urllib.request
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from data.metadata.event_metadata import EVENT_METADATA

IST = timezone(timedelta(hours=5, minutes=30))

YEAR = 2026
URL = f"https://api.jolpi.ca/ergast/f1/{YEAR}/races"


def parse_ist(date, time):
    if not time:
        return None

    dt = datetime.strptime(
        f"{date} {time}",
        "%Y-%m-%d %H:%M:%SZ"
    )

    return dt.replace(
        tzinfo=timezone.utc
    ).astimezone(IST)


def make_event(competition, session_type, dt, location):
    metadata = EVENT_METADATA["Formula 1"][session_type]

    return {
        "sport": "Formula 1",
        "competition": competition,
        "title": session_type,
        "type": session_type,
        "start_time": dt.isoformat(),
        "location": location,
        "status": "Upcoming",
        **metadata
    }


with urllib.request.urlopen(URL) as response:
    races = json.loads(response.read())["MRData"]["RaceTable"]["Races"]

events = []
now = datetime.now(IST)

for race in races:

    competition = race["raceName"]
    location = race["Circuit"]["circuitName"]

    sessions = []

    if "Qualifying" in race:
        sessions.append(("Qualifying", race["Qualifying"]))

    if "Sprint" in race:
        sessions.append(("Sprint", race["Sprint"]))

    sessions.append((
        "Race",
        {
            "date": race["date"],
            "time": race.get("time")
        }
    ))

    for session_type, session in sessions:

        dt = parse_ist(
            session["date"],
            session.get("time")
        )

        if dt and dt > now:
            events.append(
                make_event(
                    competition,
                    session_type,
                    dt,
                    location
                )
            )

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

DATA_DIR.mkdir(exist_ok=True)

with open(DATA_DIR / "f1.json", "w", encoding="utf-8") as f:
    json.dump(events, f, indent=4)

print(f"Saved {len(events)} Formula 1 events.")