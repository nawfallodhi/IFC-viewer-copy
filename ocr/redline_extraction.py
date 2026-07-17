"""
Redline Extraction Layer — Week 2, Step 4 (Redline Processing Support)

Prepares OCR + parsed document output in the format Fareez's
Redline Interpreter expects: notes, comments, dimensions, annotations.

This is the hand-off point between your OCR/parsing pipeline and his
AI review pipeline — keep this format stable since he builds on top of it.
"""

from .document_parser import parse_ocr_blocks


def extract_redline_data(ocr_blocks, source_filename=None):
    """
    Takes raw OCR blocks (from ocr_engine) and returns redline-ready output:
    notes, comments, dimensions, annotations — the format Fareez's pipeline expects.
    """
    parsed = parse_ocr_blocks(ocr_blocks)

    annotations = [
        {
            "text": block["text"],
            "confidence": block["confidence"],
            "bounding_box": block["bounding_box"]
        }
        for block in parsed["flagged_blocks"]
    ]

    return {
        "source_file": source_filename,
        "notes": parsed["notes"],
        "comments": [],  # placeholder — comments are user-added, not OCR-derived; for Fareez to populate downstream
        "dimensions": parsed["dimensions"],
        "revisions": parsed["revisions"],
        "annotations": annotations
    }
