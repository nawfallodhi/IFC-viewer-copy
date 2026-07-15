"""
Sync Architecture — Week 4, Step 3

Handles syncing local processing results back to Krafzen Cloud:
- Sends completed job results to cloud
- Handles retries for failed sync attempts
- Polls cloud for new jobs (consistent with existing worker pattern)
- Updates cloud on job status changes

Cloud endpoints are placeholders until Yehor builds them.
All sync failures are logged and retried gracefully.
"""

import logging
import time
import requests
from typing import Optional

logger = logging.getLogger(__name__)

# Loaded from config at runtime
CLOUD_API_URL = "http://localhost:8000"  # placeholder - replace with real cloud URL
SYNC_RETRY_ATTEMPTS = 3
SYNC_RETRY_DELAY = 2  # seconds between retries


def _get_headers(api_key: Optional[str] = None) -> dict:
    """Returns auth headers for cloud API calls."""
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def sync_result_to_cloud(
    job_id: str,
    result: dict,
    api_key: Optional[str] = None
) -> bool:
    """
    Sends a completed job result to Krafzen Cloud.
    Retries up to SYNC_RETRY_ATTEMPTS times on failure.

    Args:
        job_id: the job ID to sync results for
        result: the processed result to send
        api_key: optional API key for auth

    Returns:
        True if sync succeeded, False if all retries failed
    """
    payload = {
        "job_id": job_id,
        "status": "completed",
        "result": result,
        "synced_at": time.time()
    }

    for attempt in range(1, SYNC_RETRY_ATTEMPTS + 1):
        try:
            response = requests.post(
                f"{CLOUD_API_URL}/api/jobs/{job_id}/result",  # placeholder endpoint
                json=payload,
                headers=_get_headers(api_key),
                timeout=10
            )
            if response.status_code == 200:
                logger.info(f"Result synced to cloud for job {job_id}")
                return True
            else:
                logger.warning(f"Sync attempt {attempt} failed: {response.status_code}")
        except requests.exceptions.ConnectionError:
            logger.warning(f"Sync attempt {attempt}: could not reach cloud (endpoint not built yet)")
        except requests.exceptions.Timeout:
            logger.warning(f"Sync attempt {attempt}: request timed out")
        except Exception as e:
            logger.error(f"Sync attempt {attempt} unexpected error: {e}")

        if attempt < SYNC_RETRY_ATTEMPTS:
            time.sleep(SYNC_RETRY_DELAY)

    logger.error(f"Failed to sync result for job {job_id} after {SYNC_RETRY_ATTEMPTS} attempts")
    return False


def sync_status_to_cloud(
    job_id: str,
    status: str,
    api_key: Optional[str] = None
) -> bool:
    """
    Updates the cloud on a job's current status (e.g. processing, failed).
    """
    payload = {
        "job_id": job_id,
        "status": status,
        "updated_at": time.time()
    }

    try:
        response = requests.patch(
            f"{CLOUD_API_URL}/api/jobs/{job_id}/status",  # placeholder endpoint
            json=payload,
            headers=_get_headers(api_key),
            timeout=10
        )
        if response.status_code == 200:
            logger.info(f"Status synced for job {job_id}: {status}")
            return True
        else:
            logger.warning(f"Status sync failed for job {job_id}: {response.status_code}")
            return False
    except Exception as e:
        logger.warning(f"Status sync error for job {job_id}: {e} (cloud endpoint may not exist yet)")
        return False


def poll_cloud_for_jobs(
    node_id: str,
    api_key: Optional[str] = None
) -> list:
    """
    Polls Krafzen Cloud for jobs queued for this local node.
    Consistent with the polling pattern used elsewhere in the system
    (Tazwar's export_jobs worker uses the same approach).

    Returns list of job dicts, empty list if none or if cloud unreachable.
    """
    try:
        response = requests.get(
            f"{CLOUD_API_URL}/api/jobs/queued",  # placeholder endpoint
            params={"node_id": node_id},
            headers=_get_headers(api_key),
            timeout=10
        )
        if response.status_code == 200:
            jobs = response.json().get("jobs", [])
            if jobs:
                logger.info(f"Polled {len(jobs)} queued jobs from cloud")
            return jobs
        else:
            logger.warning(f"Job poll returned {response.status_code}")
            return []
    except Exception as e:
        logger.debug(f"Job poll failed (cloud endpoint may not exist yet): {e}")
        return []
