import requests
from .import config


def login():
    """
    Logs into Krafzen Cloud with credentials, stores JWT token in config.
    Returns True if successful, False otherwise.
    """
    print("...Authenticating with Krafzen...")
    payload = {
        "email": config.EMAIL,
        "password": config.PASSWORD
    }
    try:
        response = requests.post(
            f"{config.API_URL}/auth/login",  # placeholder - not built yet on cloud side
            json=payload,
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            config.JWT_TOKEN = data.get("access_token")
            print("Authentication successful")
            return True
        else:
            print(f"Auth failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers (expected - cloud endpoint not built yet)")
        return False
    except requests.exceptions.Timeout:
        print("Request to Krafzen servers timed out")
        return False


def get_headers():
    """Returns auth headers to attach to any authenticated request."""
    return {
        "Authorization": f"Bearer {config.JWT_TOKEN}",
        "Content-Type": "application/json"
    }
