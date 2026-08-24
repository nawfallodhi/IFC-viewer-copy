import time
import threading
import uvicorn
from . import config
from .auth import login
from .registration import register_device, is_registered
from .heartbeat import start_heartbeat
from .polling import start_polling
from fastapi import FastAPI
from .status import get_status
import requests

# Status API APP

status_app = FastAPI(title="Krafzen Agent Status")

@status_app.get("/agent/status")
def agent_status():
    return get_status()

@status_app.get("/agent/runtime-health")
def runtime_health():
    """proxies Zainabs health check for the dashboard"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.json()
    except:
        return {"ollama_running": False}

@status_app.get("/agent/node-status")
def node_status():
    """proxies Zainabs node status for the dashboard"""
    try:
        response = requests.get("http://localhost:8000/node-status", timeout=5)
        return response.json()
    except:
        return {"registered": False}
    
def start_status_server():
    """
    runs the status API on port 8001 in a background thread
    so the dashboard can query it without blocking the agent
    """
    uvicorn.run(status_app, host="0.0.0.0", port=8001, log_level="error")

def start_agent():

    print("Starting Krafzen Agent...")
    print("=" * 40)
    
    # step 1 - authenticate with krafzen
    authenticated = login()
    if not authenticated:
        print("Could not authenticate. Exiting.")
        return
    
    # step 2 - register device if not already registered
    if not is_registered():
        registered = register_device()
        if not registered:
            print("Could not register device. Exiting.")
            return
    else:
        print("Device already registered, skipping registration.")
    
    # step 3 - start heartbeat in background
    start_heartbeat()
    
    # step 4 - start polling in background
    start_polling()

    status_thread = threading.Thread(target=start_status_server, daemon=True)
    status_thread.start()
    print("Status API running on http://localhost:8001")
    
    print("=" * 40)
    print("Krafzen Agent is running.")
    print("Press Ctrl+C to stop.")
    print("=" * 40)
    
    # keeps the main program alive while background threads run
    try:
        while True:
            time.sleep(1)
    
    # graceful exit when user presses Ctrl+C
    except KeyboardInterrupt:
        print("\nShutting down Krafzen Agent. Goodbye.")


if __name__ == "__main__":
    start_agent()