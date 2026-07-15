"""
Routing API Routes — Week 4, Step 2

FastAPI router exposing hybrid routing endpoints.
Mounted into ai_runtime/main.py under /routing prefix.

Endpoints:
- POST /routing/route    — classify a job (local vs cloud) without processing
- POST /routing/process  — classify AND process a job end to end
- GET  /routing/status   — get status of a specific job
- GET  /routing/jobs     — list all jobs with optional status filter
- GET  /routing/stats    — summary stats (total, completed, failed etc.)
"""

import logging
from typing import Optional
from fastapi import APIRouter, Query
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from routing.classifier import classify
from routing.orchestrator import process_job
from routing.monitor import get_job, get_all_jobs, get_jobs_by_status, get_stats, JobStatus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/routing", tags=["Hybrid Routing"])


@router.post("/route")
def route_job(
    job_type: Optional[str] = None,
    filename: Optional[str] = None,
    file_size_bytes: Optional[int] = None,
    content: Optional[str] = None
):
    """
    Classifies a job and returns where it would be routed (local or cloud)
    WITHOUT actually processing it. Useful for previewing routing decisions.
    """
    classification = classify(job_type, filename, file_size_bytes, content)
    return {
        "would_route_to": classification["decision"],
        "job_type": classification["job_type"],
        "reason": classification["reason"],
        "confidence": classification["confidence"]
    }


@router.post("/process")
def process(
    job_type: Optional[str] = None,
    filename: Optional[str] = None,
    file_size_bytes: Optional[int] = None,
    content: Optional[str] = None,
    query: Optional[str] = None,
    collection: Optional[str] = "irc"
):
    """
    Classifies AND processes a job end to end.
    Returns job_id, routing decision, and result.
    """
    payload = {}
    if query:
        payload["query"] = query
    if collection:
        payload["collection"] = collection
    if content:
        payload["content"] = content
    if filename:
        payload["filename"] = filename

    return process_job(
        job_type=job_type,
        filename=filename,
        file_size_bytes=file_size_bytes,
        content=content,
        payload=payload
    )


@router.get("/status/{job_id}")
def job_status(job_id: str):
    """Returns the current status and result of a specific job."""
    job = get_job(job_id)
    if not job:
        return {"error": f"Job '{job_id}' not found"}
    return job


@router.get("/jobs")
def list_jobs(
    status: Optional[str] = Query(None, description="Filter by status: queued, processing, completed, failed, retrying")
):
    """
    Lists all jobs. Optionally filter by status.
    Example: /routing/jobs?status=failed
    """
    if status:
        try:
            job_status_filter = JobStatus(status)
            return get_jobs_by_status(job_status_filter)
        except ValueError:
            return {"error": f"Invalid status '{status}'. Valid options: queued, processing, completed, failed, retrying"}
    return get_all_jobs()


@router.get("/stats")
def routing_stats():
    """Returns summary statistics about all jobs processed by the router."""
    return get_stats()
