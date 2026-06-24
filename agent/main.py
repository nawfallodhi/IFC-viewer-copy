import time
import config
from auth import login
from registration import register_device, is_registered
from heartbeat import start_heartbeat
from polling import start_polling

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