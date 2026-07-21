"""
Processing Classifier — Week 4, Step 1

Decides whether a job should run locally or be sent to Krafzen Cloud.

Rules:
- OCR (PDFs, images, redlines, scanned drawings) → Local
- IFC/BIM files → Local (Nawfal's viewer handles these)
- Large files (>10MB) → Local (avoid cloud bandwidth/cost)
- RAG/compliance search → Local (ChromaDB is local)
- Chat/AI generation → Cloud (faster, better models there)
- Auth/billing/project management → Cloud (Yehor's backend)
- Unknown → Cloud (safe default)

This is the core of the hybrid architecture — everything flows
through here before being dispatched.
"""

import logging
import os
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)

# File size threshold for forcing local processing (10MB)
LARGE_FILE_THRESHOLD_BYTES = 10 * 1024 * 1024

# File extensions that always run locally
LOCAL_FILE_EXTENSIONS = {
    ".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif",  # OCR
    ".ifc", ".ifczip",                                   # BIM (Nawfal)
    ".dwg", ".dxf",                                      # CAD drawings
}

# File extensions that always go to cloud
CLOUD_FILE_EXTENSIONS = {
    ".rvt",  # Revit (cloud processing)
}


class JobType(str, Enum):
    OCR = "ocr"
    CHAT = "chat"
    COMPLIANCE_SEARCH = "compliance_search"
    DOCUMENT_PROCESSING = "document_processing"
    IFC_PROCESSING = "ifc_processing"
    EMBEDDING = "embedding"
    RAG_SEARCH = "rag_search"
    AUTH = "auth"
    BILLING = "billing"
    UNKNOWN = "unknown"


class RoutingDecision(str, Enum):
    LOCAL = "local"
    CLOUD = "cloud"


# Routing rules per job type
ROUTING_RULES = {
    JobType.OCR: RoutingDecision.LOCAL,
    JobType.DOCUMENT_PROCESSING: RoutingDecision.LOCAL,
    JobType.IFC_PROCESSING: RoutingDecision.LOCAL,
    JobType.EMBEDDING: RoutingDecision.LOCAL,
    JobType.RAG_SEARCH: RoutingDecision.LOCAL,
    JobType.COMPLIANCE_SEARCH: RoutingDecision.LOCAL,
    JobType.CHAT: RoutingDecision.CLOUD,
    JobType.AUTH: RoutingDecision.CLOUD,
    JobType.BILLING: RoutingDecision.CLOUD,
    JobType.UNKNOWN: RoutingDecision.CLOUD,
}


def detect_job_type(
    job_type: Optional[str] = None,
    filename: Optional[str] = None,
    content: Optional[str] = None
) -> JobType:
    """
    Detects the job type from available context.
    Priority: explicit job_type > filename extension > content keywords
    """
    # explicit job type takes priority
    if job_type:
        try:
            return JobType(job_type.lower())
        except ValueError:
            logger.warning(f"Unknown job type '{job_type}', falling back to detection")

    # detect from filename extension
    if filename:
        ext = os.path.splitext(filename)[1].lower()
        if ext in {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif"}:
            return JobType.OCR
        if ext in {".ifc", ".ifczip"}:
            return JobType.IFC_PROCESSING
        if ext in {".dwg", ".dxf"}:
            return JobType.DOCUMENT_PROCESSING

    # detect from content keywords
    if content:
        content_lower = content.lower()
        if any(kw in content_lower for kw in ["irc", "nfpa", "compliance", "code section"]):
            return JobType.COMPLIANCE_SEARCH
        if any(kw in content_lower for kw in ["search", "retrieve", "find rule"]):
            return JobType.RAG_SEARCH
        if any(kw in content_lower for kw in ["chat", "explain", "summarize", "generate"]):
            return JobType.CHAT

    return JobType.UNKNOWN


def classify(
    job_type: Optional[str] = None,
    filename: Optional[str] = None,
    file_size_bytes: Optional[int] = None,
    content: Optional[str] = None
) -> dict:
    """
    Main classification function. Returns routing decision with full reasoning.

    Args:
        job_type: explicit job type string (optional)
        filename: name of the file being processed (optional)
        file_size_bytes: size of file in bytes (optional)
        content: text content or query (optional)

    Returns:
        dict with decision, job_type, reason, and confidence
    """
    detected_type = detect_job_type(job_type, filename, content)

    # override to local if file is large regardless of job type
    if file_size_bytes and file_size_bytes > LARGE_FILE_THRESHOLD_BYTES:
        logger.info(f"Large file ({file_size_bytes} bytes) — forcing local processing")
        return {
            "decision": RoutingDecision.LOCAL,
            "job_type": detected_type,
            "reason": f"File size ({file_size_bytes / 1024 / 1024:.1f}MB) exceeds threshold, routing locally",
            "confidence": "high"
        }

    # override to local if file extension is a local type
    if filename:
        ext = os.path.splitext(filename)[1].lower()
        if ext in LOCAL_FILE_EXTENSIONS:
            return {
                "decision": RoutingDecision.LOCAL,
                "job_type": detected_type,
                "reason": f"File type '{ext}' always processed locally",
                "confidence": "high"
            }
        if ext in CLOUD_FILE_EXTENSIONS:
            return {
                "decision": RoutingDecision.CLOUD,
                "job_type": detected_type,
                "reason": f"File type '{ext}' always processed on cloud",
                "confidence": "high"
            }

    # apply standard routing rules
    decision = ROUTING_RULES.get(detected_type, RoutingDecision.CLOUD)

    return {
        "decision": decision,
        "job_type": detected_type,
        "reason": f"Job type '{detected_type}' routes to {decision} by default",
        "confidence": "medium" if detected_type == JobType.UNKNOWN else "high"
    }
