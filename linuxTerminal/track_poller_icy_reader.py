import requests
import time
from typing import Callable

class IcyStreamReader:
    def __init__(self, stream_url: str, on_change: Callable[[dict], None]):
        self.stream_url = stream_url
        self.on_change = on_change
        self.last_title = ""

    def start(self):
        headers = {
            "Icy-MetaData": "1",
            "User-Agent": "Python-IcyReader"
        }

        with requests.get(self.stream_url, headers=headers, stream=True, timeout=10) as resp:
            if "icy-metaint" not in resp.headers:
                print("❌ ICY metadata not supported on this stream.")
                return

            metaint = int(resp.headers["icy-metaint"])
            stream = resp.raw

            while True:
                # Skip audio bytes
                stream.read(metaint)

                # Read metadata length
                length_byte = stream.read(1)
                if not length_byte:
                    break

                length = ord(length_byte) * 16
                if length == 0:
                    continue

                metadata = stream.read(length).decode(errors="ignore")
                title = self._parse_stream_title(metadata)
                if title and title != self.last_title:
                    self.last_title = title
                    artist, track = self._split_artist_title(title)
                    self.on_change({
                        "artist_name": artist,
                        "track_title": track
                    })
                time.sleep(1)

    def _parse_stream_title(self, metadata: str) -> str:
        for part in metadata.split(';'):
            if part.strip().startswith("StreamTitle="):
                return part.split("=", 1)[1].strip("'")
        return ""

    def _split_artist_title(self, raw: str):
        if ' - ' in raw:
            return raw.split(' - ', 1)
        return ("", raw)


# Example usage:
if __name__ == "__main__":
    def show(track):
        print(f"🎶 {track['artist_name']} – {track['track_title']}")

    reader = IcyStreamReader("http://ice2.somafm.com/groovesalad", on_change=show)
    reader.start()
