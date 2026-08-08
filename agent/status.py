import time

job_history = []

def record_job(job_id, job_type, status, duration_ms = None,error=None):
    """
    records a job for the dashboard
    """

    job_history.append({
        "job_id" : job_id,
        "type" : job_type,
        "status" : status,
        "duration_ms" : duration_ms,
        "error": error,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    })

    if len(job_history) > 50:
        job_history.pop(0)

def get_status():
    """
    returns current agent status for dashboard
    """
    running = [j for j in job_history if j["status"] == "processing"]
    completed = [j for j in job_history if j["status"] == "completed"]
    failed = [j for j in job_history if j["status"] == "failed"]

    return{
        "running_jobs": running,
        "completed_jobs": completed,
        "failed_jobs": failed,
        "total_processed": len(job_history)
    }