import json
import socket
import subprocess

MPV_SOCKET_PATH = "/tmp/mpv-radio-socket.sock"

def play_radio(streaming_url, volume):
    process_id = subprocess.Popen([
        "mpv",
        "--no-video",
        "--cache=yes",
        "--cache-secs=2",
        f"--volume={volume}",
        f"--input-ipc-server={MPV_SOCKET_PATH}",
        streaming_url
    ])

    return process_id


def send_mpv_command(command):
    """
    Send a JSON command to mpv's IPC socket.

    Parameters:
        command (list): The mpv command as a list, e.g., ["quit"] or ["set_property", "volume", 50]

    Returns:
        dict or None: Parsed JSON response from mpv, or None if there was an error.
    """
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.connect(MPV_SOCKET_PATH)
            payload = json.dumps({"command": command}) + "\n"
            client.sendall(payload.encode("utf-8"))

            # Optional: try to receive a response
            response = client.recv(1024)
            if response:
                return json.loads(response.decode("utf-8"))
    except FileNotFoundError:
        print("❌ MPV socket not found. Is mpv running?")
    except Exception as e:
        print(f"❌ Failed to send command to mpv: {e}")
    return None

def stop_radio():
    send_mpv_command(["quit"])
    print("Stoping radio")

def set_volume(value):
    send_mpv_command(["set_property","volume",value])