import json
import sys
import importlib.util

RADIOS_CONFIG = "radios.json"

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_radio_script(script_path):
    spec = importlib.util.spec_from_file_location("radio_module", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main(radio_id, station_id, volume):
    config = load_json(RADIOS_CONFIG)
    radio_entry = config.get(radio_id)
    if not radio_entry:
        print(f"❌ Unknown radio ID: {radio_id}")
        return

    script_path = radio_entry["script"]
    stations_file = radio_entry["stations_file"]

    try:
        module = load_radio_script(script_path)
        module.play_station(station_id, stations_file, volume)
    except Exception as e:
        print(f"❌ Error while running radio script: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python radios_controller.py <radio_id> <station_id>")
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
