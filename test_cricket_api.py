import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("CRICKET_API_KEY")

SERIES_URL = "https://api.cricapi.com/v1/series"
SERIES_INFO_URL = "https://api.cricapi.com/v1/series_info"


def get_all_series():
    offset = 0
    all_series = []

    while True:
        params = {
            "apikey": API_KEY,
            "offset": offset,
            "search": ""
        }

        response = requests.get(SERIES_URL, params=params)
        response.raise_for_status()

        data = response.json()

        series = data.get("data", [])

        if not series:
            break

        all_series.extend(series)

        print(f"Fetched {len(all_series)} series...")

        offset += len(series)

    return all_series


def get_series_matches(series_id):
    params = {
        "apikey": API_KEY,
        "id": series_id
    }

    response = requests.get(SERIES_INFO_URL, params=params)
    response.raise_for_status()

    data = response.json()

    # We'll inspect the response first
    return data


if __name__ == "__main__":
    series_list = get_all_series()

    print(f"\nTotal series: {len(series_list)}")

    first = series_list[0]

    print("\nTesting series:")
    print(first["name"])

    info = get_series_matches(first["id"])

    import json
    print(json.dumps(info, indent=2))