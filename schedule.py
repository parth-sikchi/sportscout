from sports import f1
from sports import football


def get_schedule():
    events = []

    events.extend(f1.get_events())
    events.extend(football.get_events())

    events.sort(key=lambda x: x["start_time"])

    return events