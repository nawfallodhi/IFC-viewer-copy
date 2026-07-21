"""
Job Monitor — Week 4, Step 4

Tracks all jobs processed by the hybrid router:
- Status (queued, processing, completed, failed)
- Priority (critical, high, normal, low)
- Timing (created, started, completed)
- Results and errors
- Retry counts
- Duration tracking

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


class JobPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


PRIORITY_ORDER = {
    JobPriority.CRITICAL: 0,
    JobPriority.HIGH: 1,
    JobPriority.NORMAL: 2,
    JobPriority.LOW: 3
}

JOB_TYPE_PRIORITY = {
    "compliance_search": JobPriority.CRITICAL,
    "ocr": JobPriority.HIGH,
    "document_processing": JobPriority.HIGH,
    "rag_search": JobPriority.NORMAL,
    "chat": JobPriority.NORMAL,
    "embedding": JobPriority.LOW,
    "ifc_processing": JobPriority.NORMAL,
}

_jobs: Dict[str, dict] = {}
MAX_RETRIES = 3


def _infer_priority(job_type: str) -> JobPriority:
    return JOB_TYPE_PRIORITY.get(job_type, JobPriority.NORMAL)


def create_job(job_type: str, routing_decision: str, payload: Optional[dict] = None, priority: Optional[str] = None) -> str:
    job_id = str(uuid.uuid4())
    resolved_priority = JobPriority(priority) if priority else _infer_priority(job_type)
    _jobs[job_id] = {
        "job_id": job_id, "job_type": job_type, "routing": routing_decision,
        "priority": resolved_priority, "status": JobStatus.QUEUED,
        "payload": payload or {}, "result": None, "error": None,
        "retry_count": 0, "created_at": time.time(),
        "started_at": None, "completed_at": None, "duration_seconds": None
    }
    logger.info(f"Job created: {job_id} ({job_type} -> {routing_decision}, priority: {resolved_priority})")
    return job_id


def start_job(job_id: str):
    if job_id not in _jobs:
        return
    _jobs[job_id]["status"] = JobStatus.PROCESSING
    _jobs[job_id]["started_at"] = time.time()


def complete_job(job_id: str, result: dict):
    if job_id not in _jobs:
        return
    now = time.time()
    _jobs[job_id]["status"] = JobStatus.COMPLETED
    _jobs[job_id]["result"] = result
    _jobs[job_id]["completed_at"] = now
    if _jobs[job_id]["started_at"]:
        _jobs[job_id]["duration_seconds"] = round(now - _jobs[job_id]["started_at"], 3)


def fail_job(job_id: str, error: str, retry: bool = True):
    if job_id not in _jobs:
        return
    job = _jobs[job_id]
    job["error"] = error
    job["retry_count"] += 1
    if retry and job["retry_count"] < MAX_RETRIES:
        job["status"] = JobStatus.RETRYING
    else:
        job["status"] = JobStatus.FAILED
        job["completed_at"] = time.time()


def get_job(job_id: str) -> Optional[dict]:
    return _jobs.get(job_id)


def get_all_jobs(sort_by_priority: bool = False) -> List[dict]:
    jobs = list(_jobs.values())
    if sort_by_priority:
        jobs.sort(key=lambda j: (PRIORITY_ORDER.get(j["priority"], 99), j["created_at"]))
    else:
        jobs.sort(key=lambda j: j["created_at"], reverse=True)
    return jobs


def get_jobs_by_status(status: JobStatus) -> List[dict]:
    jobs = [j for j in _jobs.values() if j["status"] == status]
    jobs.sort(key=lambda j: (PRIORITY_ORDER.get(j["priority"], 99), j["created_at"]))
    return jobs


def get_queue() -> List[dict]:
    pending = [j for j in _jobs.values() if j["status"] in (JobStatus.QUEUED, JobStatus.RETRYING)]
    pending.sort(key=lambda j: (PRIORITY_ORDER.get(j["priority"], 99), j["created_at"]))
    return pending


def get_stats() -> dict:
    total = len(_jobs)
    if total == 0:
        return {"total": 0, "queued": 0, "processing": 0, "completed": 0, "failed": 0, "retrying": 0, "avg_duration_seconds": None}
    by_status = {status.value: 0 for status in JobStatus}
    for job in _jobs.values():
        by_status[job["status"]] += 1
    completed = [j for j in _jobs.values() if j["status"] == JobStatus.COMPLETED]
    durations = [j["duration_seconds"] for j in completed if j["duration_seconds"] is not None]
    avg = round(sum(durations) / len(durations), 3) if durations else None
    by_priority = {p.value: 0 for p in JobPriority}
    for job in _jobs.values():
        by_priority[job["priority"]] += 1
    return {"total": total, **by_status, "avg_duration_seconds": avg, "by_priority": by_priority}