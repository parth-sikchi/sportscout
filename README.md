# SportScout

SportScout is a personal sports calendar that aggregates sporting events from multiple sports into one chronological timeline.

## Features

- Formula 1 schedule
- Football fixtures
- Unified event timeline
- Offline JSON storage
- Modular architecture

## Project Structure

```
sportscout/
│
├── sports/
├── updaters/
├── data/
├── main.py
├── schedule.py
└── utils.py
```

## Usage

Update local fixtures

```bash
python updaters/update_all.py
```

View schedule

```bash
python main.py
```