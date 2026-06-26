import time
import threading
import requests
import config
from auth import get_headers

def send_heartbeat():
    """
    sends a single heartbeat to the cloud
    lets the cloud know this device is online and what its doing
    """
    
    payload = {
        "device_id": config.DEVICE_ID,
        "status": "online",
        "active_jobs": 0,                    # placeholder, will update when job execution is built
        "agent_version": "0.1.0"
    }
    
    try:
        response = requests.post(
            f"{config.API_URL}/agent/heartbeat",  # placeholder endpoint
            json=payload,
            headers=get_headers()
        )
        
        if response.status_code == 200:
            print("Heartbeat sent successfully")
        else:
            print(f"Heartbeat failed: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers for heartbeat.")


def start_heartbeat():
    """
    runs send_heartbeat every 30 seconds in the background
    uses threading so it doesn't block the rest of the agent
    """
    
    def heartbeat_loop():
        while True:
            send_heartbeat()
            time.sleep(config.HEARTBEAT_INTERVAL)  # wait 30 seconds then repeat
    
    # daemon=True means this thread dies when the main program exits
    thread = threading.Thread(target=heartbeat_loop, daemon=True)
    thread.start()
    
    print("Heartbeat started - running every 30 seconds in background")