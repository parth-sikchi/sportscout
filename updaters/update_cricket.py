import json
import os
import requests
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from data.metadata.event_metadata import EVENT_METADATA

load_dotenv()

API_KEY = os.getenv("CRICKET_API_KEY")
URL = "https://api.cricapi.com/v1/currentMatches"

PARAMS = {
    "apikey": API_KEY,
    "offset": 0
}


def normalize_match(match):
    name_parts = [part.strip() for part in match["name"].split(",")]

    competition = None
    stage = None

    if len(name_parts) >= 3:
        stage = name_parts[1]
        competition = name_parts[2]
    elif len(name_parts) == 2:
        competition = name_parts[1]

    event_type = match["matchType"].upper()

    if event_type not in EVENT_METADATA["Cricket"]:
        return None

    metadata = EVENT_METADATA["Cricket"][event_type]

    return {
        "sport": "Cricket",
        "competition": competition,
        "title": " vs ".join(match["teams"]),
        "type": event_type,
        "stage": stage,
        "start_time": match["dateTimeGMT"],
        "venue": match["venue"],
        "status": match["status"],
        "event_started": match["matchStarted"],
        "event_ended": match["matchEnded"],
        **metadata
    }


def update_cricket():
    response = requests.get(URL, params=PARAMS)
    response.raise_for_status()

    data = response.json()

    events = []

    for match in data["data"]:
        event = normalize_match(match)

        if event:
            events.append(event)

    with open("data/cricket.json", "w", encoding="utf-8") as f:
        json.dump(events, f, indent=4)

    print(f"Saved {len(events)} cricket events.\n")

    print("Live / Ongoing Matches:")
    for event in events:
        if not event["event_ended"]:
            print(
                f"{event['title']} | "
                f"{event['competition']} | "
                f"{event['type']} | "
                f"{event['status']}"
            )


if __name__ == "__main__":
    update_cricket()