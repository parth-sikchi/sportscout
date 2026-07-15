import json
from datetime import datetime


def get_events():
    with open("data/football.json", encoding="utf-8") as f:
        events = json.load(f)

    for event in events:
        event["start_time"] = datetime.fromisoformat(event["start_time"])

    return events