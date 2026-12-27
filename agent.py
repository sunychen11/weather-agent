import json
import os
from pathlib import Path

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


def evaluate_alerts(history, reading):
    if not history:
        print("First run: recorded quietly with no prior history.")
        return

    prev_temp = float(history[-1]["temp_c"])
    curr_temp = float(reading["temp_c"])
    temps = [float(entry["temp_c"]) for entry in history]
    record_low = min(temps)
    record_high = max(temps)

    if curr_temp < record_low:
        send_discord(
            f"New record LOW at Upper Pines: {curr_temp} °C (previous low: {record_low} °C)"
        )

    if curr_temp > record_high:
        send_discord(
            f"New record HIGH at Upper Pines: {curr_temp} °C (previous high: {record_high} °C)"
        )

    if prev_temp > 0 and curr_temp <= 0:
        send_discord(
            f"Freezing alert at Upper Pines: crossed to/below 0 °C ({prev_temp} °C -> {curr_temp} °C)"
        )

    if prev_temp < 32 and curr_temp >= 32:
        send_discord(
            f"Heat alert at Upper Pines: crossed to/above 32 °C ({prev_temp} °C -> {curr_temp} °C)"
        )


def main():
    state = load_state()
    reading = fetch_reading()
    history = state["history"]

    if history and history[-1].get("time") == reading["time"]:
        print("Duplicate reading skipped:", reading["time"])
        return

    # Temporary pipe test (remove after confirming Discord + Actions work)
    send_discord(f"Test: agent ran, temperature {reading['temp_c']} °C")

    evaluate_alerts(history, reading)
    history.append(reading)

    with STATE_FILE.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=2)

    print("Saved reading:", reading)


if __name__ == "__main__":
    main()
