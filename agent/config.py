import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("KRAFZEN_API_URL")
EMAIL = os.getenv("KRAFZEN_EMAIL")
PASSOWRD = os.getenv("KRAFZEN_PASSWORD")

JWT_TOKEN = None
DEVICE_ID = None
DEVICE_TOKEN = None

HEARTBEAT_INTERVAL = 30 # to be changed accordingly
POLL_INTERVAL = 5 # to be changed accordingly