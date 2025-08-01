import json
import subprocess
import threading

import mpv_controller
from track_poller_icy_reader import IcyStreamReader

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def play_station(station_id, stations_file, volume):
    stations = load_json(stations_file)
    station = stations.get(str(station_id))
    if not station:
        print(f"❌ Station ID '{station_id}' not found.")
        return

    station_name = station["name"]
    stream_url = station["url"]

    print(f"\n🎧 Playing: {station_name} from SomaFM\n")

    def show_metadata(metadata):
        print(f"🎶 {metadata['artist_name']} – {metadata['track_title']}")
        # Future: lcd.display(metadata['artist_name'], metadata['track_title'])

    # Start Icy metadata reader in background thread
    threading.Thread(
        target=lambda: IcyStreamReader(stream_url, show_metadata).start(),
        daemon=True
    ).start()

    return mpv_controller.play_radio(stream_url, volume)
