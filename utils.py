def print_schedule(events):
    if not events:
        print("No upcoming sporting events.")
        return

    current_day = None

    ICONS = {
        "Football": "⚽",
        "Formula 1": "🏎",
        "Cricket": "🏏",
        "Basketball": "🏀",
        "Tennis": "🎾"
    }

    for event in events:
        day = event["start_time"].strftime("%A, %d %b %Y")

        if day != current_day:
            print(f"\n{day}")
            print("-" * 55)
            current_day = day

        icon = ICONS.get(event["sport"], "🎯")
        time = event["start_time"].strftime("%I:%M %p")

        print(f"\n{time}")
        print(f"{icon}  {event['sport']}")
        print(f"Competition : {event['competition']}")
        print(f"Event       : {event['title']}")

        if event["location"] != "Unknown Venue":
            print(f"Venue       : {event['location']}")

        print(f"Status      : {event['status']}")