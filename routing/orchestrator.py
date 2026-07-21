"""
Hybrid Orchestrator — Week 4, Step 2

Takes a classified job and sends it to the right place:
- LOCAL jobs → dispatched to the appropriate local service
- CLOUD jobs → forwarded to Krafzen Cloud API

Uses .value on enums so job_type strings are clean (e.g. "ocr" not "JobType.OCR").
"""

import logging
import sys
import os
import requests
from typing import Optional

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from routing.classifier import classify, RoutingDecision
from routing.monitor import create_job, start_job, complete_job, fail_job
from routing.sync import sync_result_to_cloud, sync_status_to_cloud

logger = logging.getLogger(__name__)

CLOUD_API_URL = "http://localhost:8000"  # placeholder


def _dispatch_locally(job_type: str, payload: dict) -> dict:
    """Routes a job to the correct local service based on job type."""
    try:
        if job_type == "ocr":
            return {
                "processed_by": "local_ocr",
                "note": "Connect to ocr_engine.py for full OCR result"
            }
        elif job_type in ("rag_search", "compliance_search"):
            query = payload.get("query", "")
            collection = payload.get("collection", "irc")
            sys.path.append(os.path.join(os.path.dirname(__file__), "..", "rag"))
            from retrieval import search
            results = search(query, collection, n_results=5)
            return {
                "processed_by": "local_rag",
                "query": query,
                "collection": collection,
                "results": results
            }
        elif job_type == "document_processing":
            return {
                "processed_by": "local_document_parser",
                "note": "Connect to document_parser.py for full result"
            }
        elif job_type == "ifc_processing":
            return {
                "processed_by": "local_ifc",
                "note": "IFC processing handled by Nawfal's viewer layer"
            }
        else:
            return {
                "processed_by": "local_generic",
                "note": f"No specific local handler for job type '{job_type}'"
            }
    except Exception as e:
        raise RuntimeError(f"Local dispatch failed for '{job_type}': {e}")


def _dispatch_to_cloud(job_type: str, payload: dict, api_key: Optional[str] = None) -> dict:
    """Forwards a job to Krafzen Cloud for processing."""
    try:
        response = requests.post(
            f"{CLOUD_API_URL}/api/process",  # placeholder endpoint
            json={"job_type": job_type, "payload": payload},
            headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise RuntimeError(f"Cloud returned {response.status_code}")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Could not reach Krafzen Cloud (endpoint not built yet)")
    except requests.exceptions.Timeout:
        raise RuntimeError("Cloud request timed out")


def process_job(
    job_type: Optional[str] = None,
    filename: Optional[str] = None,
    file_size_bytes: Optional[int] = None,
    content: Optional[str] = None,
    payload: Optional[dict] = None,
    api_key: Optional[str] = None
) -> dict:
    """
    Main entry point for the hybrid orchestrator.
    1. Classifies the job (local vs cloud)
    2. Creates a job record
    3. Dispatches to the right place
    4. Syncs result to cloud
    5. Returns the result
    """
    classification = classify(job_type, filename, file_size_bytes, content)

    # Use .value to get clean strings like "ocr" not "JobType.OCR"
    decision = classification["decision"].value
    detected_type = classification["job_type"].value

    logger.info(f"Job classified as {detected_type} → {decision} ({classification['reason']})")

    job_id = create_job(detected_type, decision, payload)
    start_job(job_id)

    try:
        if decision == RoutingDecision.LOCAL.value:
            result = _dispatch_locally(detected_type, payload or {})
        else:
            result = _dispatch_to_cloud(detected_type, payload or {}, api_key)

        complete_job(job_id, result)
        sync_result_to_cloud(job_id, result, api_key)

        return {
            "job_id": job_id,
            "routing": decision,
            "job_type": detected_type,
            "reason": classification["reason"],
            "status": "completed",
            "result": result
        }

    except Exception as e:
        error_msg = str(e)
        fail_job(job_id, error_msg, retry=False)
        sync_status_to_cloud(job_id, "failed", api_key)
        logger.error(f"Job {job_id} failed: {error_msg}")

        return {
            "job_id": job_id,
            "routing": decision,
            "job_type": detected_type,
            "status": "failed",
            "error": error_msg
        }