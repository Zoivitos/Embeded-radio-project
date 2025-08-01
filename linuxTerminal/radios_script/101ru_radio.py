# 101ru_radio.py
import json
import subprocess
import urllib.request

import mpv_controller
from track_poller_http_request import TrackPoller


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def fetch_stream_url(channel_id):
    url = f"https://101.ru/api/channel/getListServersChannel/{channel_id}/channel"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read())
        result = data.get("result", [])
        return result[0]["urlStream"] if result else None

def fetch_track_metadata(channel_id):
    try:
        url = f"https://101.ru/api/channel/getTrackOnAir/{channel_id}/channel"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read())
            if data.get("status") == 1 and "result" in data:
                track = data["result"].get("short", {})
                return {
                    "track_title": track.get("titleTrack", "Unknown"),
                    "artist_name": track.get("titleExecutor", "Unknown")
                }
    except:
        pass
    return {
        "track_title": "Unknown",
        "artist_name": "Unknown"
    }

def play_station(station_id, stations_file, volume):
    stations = load_json(stations_file)
    station = stations.get(str(station_id))
    if not station:
        print(f"❌ Station ID '{station_id}' not found.")
        return

    station_name = station["name"]
    channel_id = station["channel_id"]

    stream_url = fetch_stream_url(channel_id)
    metadata = fetch_track_metadata(channel_id)
    metadata["station_name"] = station_name
    metadata["stream_url"] = stream_url

    print(f"\n🎧 Now playing:")
    print(f"📻 Station : {metadata['station_name']}")
    print(f"🎼 Artist  : {metadata['artist_name']}")
    print(f"♪ Title   : {metadata['track_title']}\n")

    # Start the stream
    process = mpv_controller.play_radio(stream_url, volume)

    # Start metadata polling using TrackPoller
    poller = TrackPoller(
        poll_interval=10,
        get_track_metadata=lambda: fetch_track_metadata(channel_id),
        on_change=lambda meta: print(f"🎶 {meta['artist_name']} – {meta['track_title']}")
    )
    poller.start()

    process.wait()
    return metadata
