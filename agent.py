import json
from pathlib import Path
import os

import requests

LATITUDE = 37.7361
LONGITUDE = -119.5625
STATE_FILE = Path("agent_state.json")

def send_discord(message):
    url = os.environ.get("DISCORD_WEBHOOK_URL")

    if not url:
        print("No webhook set. Would have sent:", message)
        return

    result = requests.post(
        url,
        json={"content": message},
        timeout=30,
    )
    print("Discord status:", result.status_code)
def load_state():
    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)
    except FileNotFoundError:
        state = {"history": []}

    if not isinstance(state, dict) or not isinstance(state.get("history"), list):
        raise ValueError("agent_state.json must contain a history list")

    return state


def fetch_reading():
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "current": "temperature_2m",
            "temperature_unit": "celsius",
        },
        timeout=30,
    )

    print("API status:", response.status_code)
    response.raise_for_status()

    data = response.json()
    current = data.get("current")

    if not isinstance(current, dict):
        raise ValueError("API response has no current weather data")

    timestamp = current.get("time")
    temperature = current.get("temperature_2m")

    if timestamp is None or temperature is None:
        raise ValueError("API response is missing time or temperature_2m")

    return {
        "time": timestamp,
        "temp_c": float(temperature),
    }


def main():
    state = load_state()
    reading = fetch_reading()
    history = state["history"]

    if history and history[-1].get("time") == reading["time"]:
        print("Duplicate reading skipped:", reading["time"])
        return

    history.append(reading)

    with STATE_FILE.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=2)

    print("Saved reading:", reading)


if __name__ == "__main__":
    main()
