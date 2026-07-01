import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("KRAFZEN_API_URL", "http://localhost:8000")
EMAIL = os.getenv("KRAFZEN_EMAIL", "")
PASSWORD = os.getenv("KRAFZEN_PASSWORD", "")

JWT_TOKEN = None
DEVICE_ID = None
DEVICE_TOKEN = None

HEARTBEAT_INTERVAL = 30  # seconds
POLL_INTERVAL = 5        # seconds

TOKEN_FILE = "device_token.json"
