import json
import subprocess
import sys
import os
import threading
import time
import requests
from bs4 import BeautifulSoup

import mpv_controller


def monitor_track_title(station_id, stations_file, interval=3):
    try:
        with open(stations_file, "r", encoding="utf-8") as f:
            stations = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load stations file: {e}")
        return

    station = stations.get(station_id)
    if not station:
        print(f"❌ Station ID '{station_id}' not found.")
        return

    url = station.get("metadata_url")
    name = station.get("name", "Unknown")

    # Fallback for stations without metadata_url
    if not url:
        print(f"🎶 Unknown Artist – Unknown Title")
        return

    print(f"🔍 Monitoring track titles for: {name}")
    last_title = None

    while True:
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            history_div = soup.find("div", {"data-sentry-component": "LimitedTrackHistory"})

            if history_div:
                children = history_div.find_all("div", recursive=False)
                if len(children) >= 4:
                    current = children[3].find_all("div", recursive=False)
                    if len(current) >= 2:
                        artist = current[0].get_text(strip=True)
                        title = current[1].get_text(strip=True)
                        full_title = f"{artist} – {title}"

                        if full_title != last_title:
                            print(f"🎶 {full_title}")
                            last_title = full_title
        except Exception as e:
            print(f"⚠️ Metadata fetch error: {e}")

        time.sleep(interval)

def play_station(station_id, stations_file, volume):
    if not os.path.exists(stations_file):
        print(f"❌ Stations file not found: {stations_file}")
        return

    with open(stations_file, "r", encoding="utf-8") as f:
        stations = json.load(f)

    station = stations.get(station_id)
    if not station:
        print(f"❌ Station ID '{station_id}' not found.")
        return

    stream_url = station.get("streaming_link")
    station_name = station.get("name", "Unknown Station")

    # Start metadata monitor (even if fallback)
    monitor_thread = threading.Thread(
        target=monitor_track_title,
        args=(station_id, stations_file),
        daemon=True
    )
    monitor_thread.start()

    print(f"🎧 Now playing: {station_name}")
    try:
        return mpv_controller.play_radio(stream_url, volume)
    except FileNotFoundError:
        print("❌ 'mpv' not found. Please install it to enable playback.")
