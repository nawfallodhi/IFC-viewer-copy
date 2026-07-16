import time
import threading
import requests
import config
from auth import get_headers

AI_RUNTIME_URL = "http://localhost:8000"

def check_ai_runtime_health():
    """
    checks if Zainabs ai_runtime is runnning before attempting any jobs
    """
    try:
        response = requests.get(f"{AI_RUNTIME_URL}/health",timeout=5)
        if response.status == 200:
            data = response.json()
            return data.get("ollama_running",False)
    except requests.exceptions.ConnectionError:
        return False

def process_ocr_job(job):
    """
    handles OCR jobs zainab
    """
    print(f"Processing OCR job {job['job_id']}...")

    file_path = job.get("file_path")
    if not file_path:
        print("No file path provided")
        return False
    try:
        with open(file_path, "rb") as f:
            filename = file_path.split("\\")[-1].split("/")[-1]
            files = {"file": (filename,f)}
            response = requests.post(
                f"{AI_RUNTIME_URL}/ocr",
                files =files,
                timeout=120
            )

        if response.status_code == 200:
            print(f"OCR job {job['job_id']} completed successfully")
            return response.json()
        else:
            print(f"OCR job failed: {response.status_code}")
            return False
    except FileNotFoundError:
        print("File not found:", file_path)
        return False
    except requests.exceptions.ConnectionError:
        print("Could not reach ai_runtime")
        return False


def process_ifc_job(job):
    """
    handles IFC processing jobs
    will run Richard's IFC parser here    """
    print(f"Processing IFC job {job['job_id']}...")
    # --- Richard's IFC processor goes here ---
    return True


def process_geometry_job(job):
    """
    will run Richard's geometry engine here
    """
    print(f"Processing Geometry job {job['job_id']}...")
    # --- Richard's geometry engine goes here ---
    return True


def process_review_job(job):
    """
    handles review jobs
    will connect to Fareez's review engine here
    """
    print(f"Processing Review job {job['job_id']}...")
    # --- Fareez's review engine goes here ---
    return True


def update_job_status(job_id, status, error=None):
    """
    tells the cloud what status a job is at
    
    possible statuses:
    - queued    → set by cloud when job is created (not set by agent)
    - Processing   → set by agent when it picks up the job
    - completed → set by agent when job finishes successfully
    - failed    → set by agent when something goes wrong
    """
    
    payload = {
        "status": status,
        "device_id": config.DEVICE_ID
    }
    
    # if there's an error message attach it
    if error:
        payload["error_message"] = error
    
    try:
        response = requests.post(
            f"{config.API_URL}/jobs/{job_id}/advance",  # placeholder endpoint
            json=payload,
            headers=get_headers()
        )
        
        if response.status_code == 200:
            print(f"Job {job_id} status updated to: {status}")
        else:
            print(f"Failed to update job status: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers to update job status.")


def process_job(job):
    """
    receives a job from the cloud and routes it to the correct handler
    based on job type
    """
    
    job_id = job["job_id"]
    job_type = job["type"]
    
    print(f"picking up job {job_id} - type: {job_type}")
    
    # tell cloud this job is now running/processing
    update_job_status(job_id, "Processing")
    
    try:
        # route to correct handler based on job type
        if job_type == "ocr":
            success = process_ocr_job(job)
        
        elif job_type == "ifc":
            success = process_ifc_job(job)
        
        elif job_type == "geometry":
            success = process_geometry_job(job)
        
        elif job_type == "review":
            success = process_review_job(job)
        
        else:
            # unknown job type
            print(f"Unknown job type: {job_type}")
            update_job_status(job_id, "failed", error=f"Unknown job type: {job_type}")
            return
        
        # if handler returned True - job succeeded
        if success:
            update_job_status(job_id, "completed")
        else:
            update_job_status(job_id, "failed", error="Job returned unsuccessful")
    
    # catches any unexpected crash during processing
    except Exception as e:
        print(f"Job {job_id} crashed: {str(e)}")
        update_job_status(job_id, "failed", error=str(e))


def poll_jobs():
    """
    asks the cloud once if there are any jobs waiting
    """
    
    try:
        response = requests.get(
            f"{config.API_URL}/jobs/{job_id}/",  # placeholder endpoint
            headers=get_headers(),
            params={"device_id": config.DEVICE_ID}
        )
        
        if response.status_code == 200:
            jobs = response.json().get("jobs", [])
            
            if jobs:
                print(f"Found {len(jobs)} job(s)")
                for job in jobs:
                    process_job(job)
            else:
                print("No jobs pending")
        
        else:
            print(f"Polling failed: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("Could not reach Krafzen servers while polling.")


def start_polling():
    """
    runs poll_jobs every 10 seconds in the background
    """
    
    def polling_loop():
        while True:
            poll_jobs()
            time.sleep(config.POLL_INTERVAL)
    
    thread = threading.Thread(target=polling_loop, daemon=True)
    thread.start()
    
    print("Polling started - checking for jobs every 10 seconds")