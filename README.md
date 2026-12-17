# SportScout

SportScout is a personal sports calendar that aggregates sporting events from multiple sports into one chronological timeline. It works offline: updaters fetch schedules into `data/`, and the app reads only those local files.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then add your API keys
```

## Usage

Refresh every sport (a failing source keeps its old data and doesn't stop the others):

```bash
python updaters/update_all.py
```

Refresh one sport: `python updaters/update_f1.py`

View the schedule (times are shown in your computer's timezone):

```bash
python main.py
```

Run the tests: `pytest`

## Project structure

```
sportscout/
├── core/
│   ├── event.py      # normalized event schema: make_event + validate_event
│   ├── storage.py    # read/write data/<sport>.json
│   ├── settings.py   # API keys from .env
│   └── durations.py  # estimated event lengths per sport and type
├── updaters/         # one file per sport: fetch() -> normalized events
├── data/             # offline snapshot, one file per sport
├── docs/             # data source research
├── scripts/          # one-off API explorations
├── tests/
├── main.py
├── schedule.py
└── utils.py          # terminal display
```

## Event schema

Every sport is stored in the same shape, so the rest of the app never needs to know where an event came from.

| Field | Required | Notes |
|---|---|---|
| `id` | yes | `<source>:<provider id>`, stable across refreshes |
| `sport`, `competition`, `title`, `type` | yes | e.g. `Formula 1`, `Japanese Grand Prix`, `Japanese Grand Prix Race`, `Race` |
| `start_time` | yes | ISO 8601, always UTC |
| `status` | yes | `scheduled`, `live`, `finished`, `postponed` or `cancelled` |
| `source` | yes | which provider it came from |
| `estimated_end` | no | UTC, from `core/durations.py` |
| `stage`, `venue` | no | e.g. `Round 3`, `Matchday 21`; venue name |
| `status_detail` | no | the provider's own status text, e.g. a cricket result |

Each `data/<sport>.json` wraps its events with `sport`, `source` and `fetched_at`.

## Adding a sport

1. Create `updaters/update_<sport>.py` with `KEY`, `SPORT`, `SOURCE`, a `fetch()` that returns events built with `core.event.make_event`, and an `update()` that saves them.
2. Add it to `UPDATERS` in `updaters/update_all.py`.
3. Add typical durations to `core/durations.py` and record the source in `docs/SPORT_DATA_SOURCES.md`.
