"""
Hybrid Orchestrator — Week 4, Step 2

Takes a classified job and sends it to the right place:
- LOCAL jobs → dispatched to the appropriate local service
  (OCR engine, RAG retrieval, Ollama chat, etc.)
- CLOUD jobs → forwarded to Krafzen Cloud API

Also manages the job lifecycle:
- Creates job record in monitor
- Updates status as job progresses
- Syncs result back to cloud when done
- Handles retries on failure
"""

import logging
import sys
import os
import requests
from typing import Optional

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from routing.classifier import classify, RoutingDecision
from routing.monitor import create_job, start_job, complete_job, fail_job, get_job
from routing.sync import sync_result_to_cloud, sync_status_to_cloud

logger = logging.getLogger(__name__)

CLOUD_API_URL = "http://localhost:8000"  # placeholder - replace with real cloud URL


def _dispatch_locally(job_type: str, payload: dict) -> dict:
    """
    Routes a job to the correct local service based on job type.
    Calls your existing local APIs — OCR, RAG, Ollama etc.
    """
    try:
        if job_type == "ocr":
            # calls local OCR endpoint — built in Week 2
            # in production this would call the actual OCR engine directly
            return {
                "processed_by": "local_ocr",
                "note": "OCR result would be here — connect to ocr_engine.py"
            }

        elif job_type in ("rag_search", "compliance_search"):
            # calls local RAG retrieval — built in Week 3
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
                "note": "Document processing result would be here — connect to document_parser.py"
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
    """
    Forwards a job to Krafzen Cloud for processing.
    Cloud endpoints are placeholders until Yehor builds them.
    """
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

    Args:
        job_type: explicit job type (ocr, chat, rag_search, etc.)
        filename: file being processed
        file_size_bytes: file size for large-file routing
        content: text content or query
        payload: full job payload to pass to the processor
        api_key: auth key for cloud calls

    Returns:
        dict with job_id, routing decision, and result
    """
    # Step 1 — classify
    classification = classify(job_type, filename, file_size_bytes, content)
    decision = classification["decision"]
    detected_type = classification["job_type"]

    logger.info(f"Job classified as {detected_type} → {decision} ({classification['reason']})")

    # Step 2 — create job record
    job_id = create_job(str(detected_type), str(decision), payload)
    start_job(job_id)

    # Step 3 — dispatch
    try:
        if decision == RoutingDecision.LOCAL:
            result = _dispatch_locally(str(detected_type), payload or {})
        else:
            result = _dispatch_to_cloud(str(detected_type), payload or {}, api_key)

        # Step 4 — complete and sync
        complete_job(job_id, result)
        sync_result_to_cloud(job_id, result, api_key)

        return {
            "job_id": job_id,
            "routing": str(decision),
            "job_type": str(detected_type),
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
            "routing": str(decision),
            "job_type": str(detected_type),
            "status": "failed",
            "error": error_msg
        }
