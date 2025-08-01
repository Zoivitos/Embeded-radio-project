# track_poller_http_request.py
import threading
import time
from typing import Callable, Dict, Optional

class TrackPoller:
    def __init__(
        self,
        poll_interval: int,
        get_track_metadata: Callable[[], Optional[Dict[str, str]]],
        on_change: Callable[[Dict[str, str]], None]
    ):
        """
        :param poll_interval: How often to poll (in seconds)
        :param get_track_metadata: A function that returns current track metadata
        :param on_change: A callback triggered only when metadata changes
        """
        self.poll_interval = poll_interval
        self.get_track_metadata = get_track_metadata
        self.on_change = on_change
        self._last_metadata = {
            "track_title": "",
            "artist_name": ""
        }
        self._thread = None

    def _loop(self):
        while True:
            try:
                metadata = self.get_track_metadata() or {}
                title = metadata.get("track_title", "")
                artist = metadata.get("artist_name", "")

                if (title != self._last_metadata["track_title"] or
                    artist != self._last_metadata["artist_name"]):
                    self._last_metadata = {
                        "track_title": title,
                        "artist_name": artist
                    }
                    self.on_change(self._last_metadata)

            except Exception as e:
                print(f"[TrackPoller] Error during polling: {e}")

            time.sleep(self.poll_interval)

    def start(self):
        if self._thread and self._thread.is_alive():
            return  # Already running
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
