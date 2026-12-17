from datetime import datetime, timedelta, timezone

import pytest

from core.event import InvalidEvent, make_event, validate_event
from core.storage import load_events, save_events
from updaters import update_cricket, update_f1, update_football

IST = timezone(timedelta(hours=5, minutes=30))


def sample(**overrides):
    args = dict(
        sport="Formula 1",
        competition="Abu Dhabi Grand Prix",
        title="Abu Dhabi Grand Prix Race",
        type="Race",
        start_time=datetime(2026, 12, 6, 18, 30, tzinfo=IST),
        source="test",
    )
    args.update(overrides)
    return make_event(**args)


def test_times_are_stored_in_utc_with_estimated_end():
    event = sample()
    assert event["start_time"] == "2026-12-06T13:00:00+00:00"
    assert event["estimated_end"] == "2026-12-06T15:00:00+00:00"


def test_ids_are_stable():
    assert sample()["id"] == sample()["id"]
    assert sample(source_id="2026-24-race")["id"] == "test:2026-24-race"


def test_validator_rejects_bad_events():
    event = sample()
    for broken in (
        {**event, "status": "Upcoming"},
        {**event, "start_time": "2026-12-06T18:30:00+05:30"},
        {**event, "location": "Yas Marina"},
        {k: v for k, v in event.items() if k != "title"},
    ):
        with pytest.raises(InvalidEvent):
            validate_event(broken)


def test_save_and_load_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr("core.storage.DATA_DIR", tmp_path)
    save_events("f1", "Formula 1", "test", [sample()])
    (event,) = load_events(tmp_path)
    assert event["start_time"] == datetime(2026, 12, 6, 13, 0, tzinfo=timezone.utc)


def test_save_rejects_duplicate_ids(tmp_path, monkeypatch):
    monkeypatch.setattr("core.storage.DATA_DIR", tmp_path)
    with pytest.raises(InvalidEvent):
        save_events("f1", "Formula 1", "test", [sample(), sample()])


def test_f1_race_mapping():
    race = {
        "season": "2027", "round": "3", "raceName": "Japanese Grand Prix",
        "date": "2027-04-04", "time": "05:00:00Z",
        "Circuit": {"circuitName": "Suzuka Circuit"},
        "Qualifying": {"date": "2027-04-03", "time": "06:00:00Z"},
        "Sprint": {"date": "2027-04-03"},  # time not announced: skipped
    }
    now = datetime(2027, 1, 1, tzinfo=timezone.utc)
    events = update_f1.race_events(race, now)
    assert [e["type"] for e in events] == ["Qualifying", "Race"]
    assert events[1]["id"] == "jolpica:2027-3-race"
    assert events[1]["status"] == "scheduled"


def test_football_match_mapping():
    match = {
        "id": 501, "utcDate": "2027-01-10T15:00:00Z", "status": "TIMED",
        "stage": "REGULAR_SEASON", "matchday": 21,
        "competition": {"name": "Premier League"},
        "homeTeam": {"name": "Arsenal FC"}, "awayTeam": {"name": None},
    }
    event = update_football.match_event(match)
    assert event["title"] == "Arsenal FC vs TBD"
    assert event["stage"] == "Matchday 21"
    assert event["status"] == "scheduled"


def test_cricket_match_mapping():
    match = {
        "id": "abc", "name": "India vs England, 2nd ODI, England tour of India, 2027",
        "matchType": "odi", "dateTimeGMT": "2027-02-01T08:00:00",
        "teams": ["India", "England"], "venue": "Wankhede",
        "status": "Match not started", "matchStarted": False, "matchEnded": False,
    }
    event = update_cricket.match_event(match)
    assert event["stage"] == "2nd ODI"
    assert event["competition"] == "England tour of India, 2027"
    assert event["start_time"] == "2027-02-01T08:00:00+00:00"
