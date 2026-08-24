import requests
from . import config


#logs into krafzen with credentials, returns a jwt token
def login():
    print("...Authenticating with Krafzen...")

    data_load = {
        "email": config.EMAIL,
        "password": config.PASSWORD
    }

    try:
        response = requests.post(
            f"{config.API_URL}/auth/login", #placeholder
            json = data_load
        )

        if response.status_code == 200:  #request successful
            data = response.json()

            config.JWT_TOKEN = data["access_token"]

            print("Authentication successful")
            return True
        
        else:
            print("Auth failed", response.status_code)
            return False


    except requests.exceptions.ConnectionError:
        print("Could not reach krafzen servers")
        return False
    
#returns auth headers (need to call whenever making api call)    
def get_headers():
    return {
        "Authorization": f"Bearer {config.JWT_TOKEN}",
        "Content-Type": "application/json"
    }