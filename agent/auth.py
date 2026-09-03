import requests
from . import config


# Logs into Krafzen with credentials, returns a JWT token
def login():
    print("...Authenticating with Krafzen...")

    data_load = {
        "email": config.EMAIL,
        "password": config.PASSWORD
    }

    try:
        response = requests.post(
            f"{config.API_URL}/auth/login",
            json=data_load
        )

        if response.status_code == 200:
            data = response.json()

            config.JWT_TOKEN = data["access_token"]

            print("Authentication successful")
            return True

        else:
            print("Auth failed", response.status_code)
            return False

    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers")
        return False


# Headers for requests authenticated with the User JWT.
# Used for things like device registration.
def get_headers():
    return {
        "Authorization": f"Bearer {config.JWT_TOKEN}",
        "Content-Type": "application/json"
    }


# Headers for requests authenticated with the registered Device Token.
# Used for heartbeat, job polling, and job status updates.
def get_device_headers():
    if not config.DEVICE_TOKEN:
        print("Warning: No device token available")
        return {
            "Content-Type": "application/json"
        }

    return {
        "Authorization": f"Bearer {config.DEVICE_TOKEN}",
        "Content-Type": "application/json"
    }