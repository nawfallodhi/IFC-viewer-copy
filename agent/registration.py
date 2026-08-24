import uuid
import platform
import json
import os
import requests
from . import config
from .auth import get_headers


def get_device_info():
    """Collects identifying info about this local machine."""
    return {
        "device_id": str(uuid.uuid4()),
        "os": platform.system(),
        "os_version": platform.version(),
        "machine_name": platform.node(),
        "processor": platform.processor()
    }


def save_token_to_file():
    """Persists device_id and device_token to a local file so it survives restarts."""
    data = {
        "device_id": config.DEVICE_ID,
        "device_token": config.DEVICE_TOKEN
    }
    with open(config.TOKEN_FILE, "w") as f:
        json.dump(data, f)
    print(f"Device credentials saved to {config.TOKEN_FILE}")


def load_token_from_file():
    """Loads device_id and device_token from file if they exist, into config."""
    if not os.path.exists(config.TOKEN_FILE):
        return False
    try:
        with open(config.TOKEN_FILE, "r") as f:
            data = json.load(f)
        config.DEVICE_ID = data.get("device_id")
        config.DEVICE_TOKEN = data.get("device_token")
        if config.DEVICE_ID and config.DEVICE_TOKEN:
            print(f"Loaded existing device registration: {config.DEVICE_ID}")
            return True
        return False
    except (json.JSONDecodeError, KeyError):
        print("Token file was corrupted or incomplete, ignoring it.")
        return False


def register_device():
    """
    Registers this machine with Krafzen Cloud (only needs to run once).
    Saves the returned device_id/device_token to disk so it persists across restarts.
    """
    # If we already have valid saved credentials, skip re-registering
    if load_token_from_file():
        print("Device already registered, skipping registration.")
        return True

    print("Registering device...")
    device_info = get_device_info()
    try:
        response = requests.post(
            f"{config.API_URL}/agent/register",  # placeholder - not built yet on cloud side
            json=device_info,
            headers=get_headers(),
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            config.DEVICE_ID = data["device_id"]
            config.DEVICE_TOKEN = data["device_token"]
            save_token_to_file()
            print(f"Device registered: {config.DEVICE_ID}")
            return True
        else:
            print(f"Device registration failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers during registration (expected - cloud endpoint not built yet)")
        return False
    except requests.exceptions.Timeout:
        print("Registration request timed out")
        return False


def is_registered():
    """Returns True if this device has a stored device token."""
    return config.DEVICE_TOKEN is not None
