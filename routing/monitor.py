"""
Job Monitor — Week 4, Step 4

Tracks all jobs processed by the hybrid router:
- Status (queued, processing, completed, failed)
- Timing (created, started, completed)
- Results and errors
- Retry counts

In-memory for now (Week 4). In production this would persist
to a database so jobs survive restarts.
"""

import logging
import time
import uuid
from enum import Enum
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


# In-memory job store
# Format: { job_id: { status, job_type, routing, created_at, ... } }
_jobs: Dict[str, dict] = {}

MAX_RETRIES = 3


def create_job(
    job_type: str,
    routing_decision: str,
    payload: Optional[dict] = None
) -> str:
    """
    Creates a new job record and returns the job_id.
    Called when a job is first received by the router.
    """
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {
        "job_id": job_id,
        "job_type": job_type,
        "routing": routing_decision,
        "status": JobStatus.QUEUED,
        "payload": payload or {},
        "result": None,
        "error": None,
        "retry_count": 0,
        "created_at": time.time(),
        "started_at": None,
        "completed_at": None,
    }
    logger.info(f"Job created: {job_id} ({job_type} → {routing_decision})")
    return job_id


def start_job(job_id: str):
    """Marks a job as processing."""
    if job_id not in _jobs:
        logger.error(f"Job {job_id} not found")
        return
    _jobs[job_id]["status"] = JobStatus.PROCESSING
    _jobs[job_id]["started_at"] = time.time()
    logger.info(f"Job started: {job_id}")


def complete_job(job_id: str, result: dict):
    """Marks a job as completed and stores the result."""
    if job_id not in _jobs:
        logger.error(f"Job {job_id} not found")
        return
    _jobs[job_id]["status"] = JobStatus.COMPLETED
    _jobs[job_id]["result"] = result
    _jobs[job_id]["completed_at"] = time.time()
    duration = _jobs[job_id]["completed_at"] - _jobs[job_id]["started_at"]
    logger.info(f"Job completed: {job_id} in {duration:.2f}s")


def fail_job(job_id: str, error: str, retry: bool = True):
    """
    Marks a job as failed. If retry=True and retries remain,
    marks it as RETRYING instead so orchestrator can try again.
    """
    if job_id not in _jobs:
        logger.error(f"Job {job_id} not found")
        return

    job = _jobs[job_id]
    job["error"] = error
    job["retry_count"] += 1

    if retry and job["retry_count"] < MAX_RETRIES:
        job["status"] = JobStatus.RETRYING
        logger.warning(f"Job {job_id} failed, retrying ({job['retry_count']}/{MAX_RETRIES}): {error}")
    else:
        job["status"] = JobStatus.FAILED
        job["completed_at"] = time.time()
        logger.error(f"Job {job_id} permanently failed after {job['retry_count']} attempts: {error}")


def get_job(job_id: str) -> Optional[dict]:
    """Returns the full job record for a given job_id."""
    return _jobs.get(job_id)


def get_all_jobs() -> List[dict]:
    """Returns all jobs, sorted by creation time (newest first)."""
    return sorted(_jobs.values(), key=lambda j: j["created_at"], reverse=True)


def get_jobs_by_status(status: JobStatus) -> List[dict]:
    """Returns all jobs with a specific status."""
    return [j for j in _jobs.values() if j["status"] == status]


def get_stats() -> dict:
    """Returns summary statistics about all jobs."""
    total = len(_jobs)
    if total == 0:
        return {"total": 0, "queued": 0, "processing": 0, "completed": 0, "failed": 0, "retrying": 0}

    by_status = {}
    for status in JobStatus:
        by_status[status.value] = len(get_jobs_by_status(status))

    completed_jobs = get_jobs_by_status(JobStatus.COMPLETED)
    avg_duration = None
    if completed_jobs:
        durations = [
            j["completed_at"] - j["started_at"]
            for j in completed_jobs
            if j["started_at"] and j["completed_at"]
        ]
        if durations:
            avg_duration = round(sum(durations) / len(durations), 2)

    return {
        "total": total,
        **by_status,
        "avg_completion_seconds": avg_duration
    }
