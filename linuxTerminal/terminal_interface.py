# terminal_interface.py
import subprocess
import time
import json
from pathlib import Path
import threading
import os
import re

import mpv_controller

RADIOS_CONFIG = "radios.json"
KEY_REFRESH_INTERVAL = 0.2
PARAMS_FILE = "./settings.json"

class RadioController:
    def __init__(self):
        self.radio_list = []
        self.station_map = {}
        self.current_radio_index = self.get_setting("current_radio_index")
        self.current_station_index = int(self.get_setting("station")) - 1
        self.current_volume = int(self.get_setting("volume"))
        self.load_stations()

    def load_stations(self):
        if not Path(RADIOS_CONFIG).exists():
            print("radios.json not found.")
            return

        with open(RADIOS_CONFIG, "r", encoding="utf-8") as f:
            radios = json.load(f)

        for radio_id, info in radios.items():
            self.radio_list.append(radio_id)
            stations_file = info.get("stations_file")
            if stations_file and Path(stations_file).exists():
                with open(stations_file, "r", encoding="utf-8") as sf:
                    stations = json.load(sf)
                    self.station_map[radio_id] = list(stations.keys())

    def update_param(self, key, value):
        # Load existing parameters or initialize an empty dict
        if os.path.exists(PARAMS_FILE):
            try:
                with open(PARAMS_FILE, "r") as f:
                    params = json.load(f)
            except json.JSONDecodeError:
                print("⚠️ JSON file corrupted. Starting fresh.")
                params = {}
        else:
            params = {}

        # Update or create the key
        params[key] = value

        # Write back to the file
        with open(PARAMS_FILE, "w") as f:
            json.dump(params, f, indent=4)

    def current_radio(self):
        return self.radio_list[self.current_radio_index]

    def current_station(self):
        radio = self.current_radio()
        return self.station_map.get(radio, [])[self.current_station_index]

    def switch_station(self):
        self.stop_station()

        radio = self.current_radio()
        station = self.current_station()

        print(f"▶️ Switching to: {radio} {station}")

        return  subprocess.Popen(["python3", "radios_controller.py", radio, station, str(self.current_volume)], preexec_fn=os.setsid)

    def stop_station(self):
        mpv_controller.stop_radio()


    def next_radio(self):
        self.current_radio_index = (self.current_radio_index + 1) % len(self.radio_list)
        self.current_station_index = 0
        self.switch_station()

    def prev_radio(self):
        self.current_radio_index = (self.current_radio_index - 1) % len(self.radio_list)
        self.current_station_index = 0
        self.switch_station()

    def next_station(self):
        radio = self.current_radio()
        station_ids = self.station_map.get(radio, [])
        if not station_ids:
            return
        self.current_station_index = (self.current_station_index + 1) % len(station_ids)
        self.switch_station()

    def prev_station(self):
        radio = self.current_radio()
        station_ids = self.station_map.get(radio, [])
        if not station_ids:
            return
        self.current_station_index = (self.current_station_index - 1) % len(station_ids)
        self.switch_station()

    def get_setting(self, key, default=None):
        try:
            with open(PARAMS_FILE, "r") as f:
                settings = json.load(f)
            return settings.get(key, default)
        except Exception:
            return default

    def save_current_state(self):
        self.update_param("current_radio_index", self.current_radio_index)
        self.update_param("radio", self.current_radio())
        self.update_param("station", self.current_station())
        self.update_param("volume", self.current_volume)

    def run_keyboard_input(self):
        print("🎹 Keyboard test mode:")
        print("  a = previous radio\n  e = next radio")
        print("  s = previous station\n  z = next station")
        print("  volume [in] = change volume \n  q = quit")
        self.switch_station()

        def listen():
            while True:
                key = input().strip().lower()
                if key == "a":
                    self.prev_radio()
                elif key == "e":
                    self.next_radio()
                elif key == "s":
                    self.prev_station()
                elif key == "z":
                    self.next_station()
                elif re.match(r"volume\s+(\d+)", key):
                    command = re.match(r"volume\s+(\d+)", key)
                    volume_value = int(command.group(1))
                    mpv_controller.set_volume(volume_value)
                    self.current_volume = volume_value
                elif key == "q":
                    self.save_current_state()
                    self.stop_station()
                    break

        threading.Thread(target=listen).start()

if __name__ == "__main__":
    controller = RadioController()
    controller.run_keyboard_input()
