import uuid
import platform
import requests
import config
from auth import get_headers

def get_device_info():
    return {
        "device_id": str(uuid.uuid4()),  # generates a unique ID for this machine
        "os": platform.system(),          # Windows, Linux, Mac
        "os_version": platform.version(), # exact OS version
        "machine_name": platform.node(),  # computer's name on the network
        "processor": platform.processor() # CPU info
    }

# registers machine on cloud, only has to be run once, device token gets saved after

"""
IMPORTANT

Right now DEVICE_TOKEN lives in memory (config.py) and disappears when the agent restarts. In the real version we have to save it to a local file so it persists.

"""
def register_device():
    print("registering device...")

    device_info = get_device_info()

    try:
        response = requests.post(
            f"{config.API_URL}/agent/register", #placeholder once again
            json= device_info,
            headers=get_headers()               # attaching jwt so auth remains
        )

        if response.status_code == 200:
            data = response.json()

            config.DEVICE_ID = data["device_id"]
            config.DEVICE_TOKEN = data["device_token"]

            print("Device registered,",config.DEVICE_ID)
            return True
        else:
            print("device reg failed, ",response.status_code)
            return False
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers during registration.")
        return False
    

def is_registered():
    return config.DEVICE_TOKEN is not None