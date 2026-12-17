ICONS = {
    "Football": "⚽",
    "Formula 1": "🏎",
    "Cricket": "🏏",
    "Basketball": "🏀",
    "Tennis": "🎾",
}


def print_schedule(events):
    if not events:
        print("No upcoming sporting events.")
        return

    current_day = None

    for event in events:
        start = event["start_time"].astimezone()  # viewer's local timezone
        day = start.strftime("%A, %d %b %Y")

        if day != current_day:
            print(f"\n{day}")
            print("-" * 55)
            current_day = day

        icon = ICONS.get(event["sport"], "🎯")

        print(f"\n{start.strftime('%I:%M %p')}")
        print(f"{icon}  {event['sport']}")
        print(f"Competition : {event['competition']}")
        print(f"Event       : {event['title']}")

        if event.get("venue"):
            print(f"Venue       : {event['venue']}")

        print(f"Status      : {event['status'].capitalize()}")

        detail = event.get("status_detail")
        if detail and not detail.isupper():  # skip raw codes like "TIMED"
            print(f"Detail      : {detail}")
