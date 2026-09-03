import time
import threading
import requests
from . import config
from .auth import get_device_headers

_last_heartbeat_status = {"sent": False, "timestamp": None, "error": None}


def send_heartbeat():
    """Sends a single heartbeat to the cloud, reporting this node is online."""
    payload = {
        "device_id": config.DEVICE_ID,
        "status": "online",
        "active_jobs": 0,  # placeholder until job execution is built (Week 4 hybrid routing)
        "agent_version": "0.1.0"
    }

    try:
        response = requests.post(
            f"{config.API_URL}/agent/heartbeat",  # placeholder - not built yet on cloud side
            json=payload,
            headers=get_device_headers(),
            timeout=5
        )
        if response.status_code == 200:
            print("Heartbeat sent successfully")
            _last_heartbeat_status.update(sent=True, timestamp=time.time(), error=None)
        else:
            print(f"Heartbeat failed: {response.status_code}")
            _last_heartbeat_status.update(sent=False, error=f"status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers for heartbeat (expected - cloud endpoint not built yet)")
        _last_heartbeat_status.update(sent=False, error="connection error")
    except requests.exceptions.Timeout:
        print("Heartbeat request timed out")
        _last_heartbeat_status.update(sent=False, error="timeout")


def get_last_heartbeat_status():
    """Returns the result of the most recent heartbeat attempt."""
    return _last_heartbeat_status


def start_heartbeat():
    """Runs send_heartbeat repeatedly in a background thread, every HEARTBEAT_INTERVAL seconds."""
    def heartbeat_loop():
        while True:
            send_heartbeat()
            time.sleep(config.HEARTBEAT_INTERVAL)

    thread = threading.Thread(target=heartbeat_loop, daemon=True)
    thread.start()
    print(f"Heartbeat started - running every {config.HEARTBEAT_INTERVAL} seconds in background")
