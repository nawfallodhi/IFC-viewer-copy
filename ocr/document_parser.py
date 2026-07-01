"""
Document Parser — Week 2, Step 2 (Engineering Document Parsing)

Takes raw OCR text blocks and extracts structured engineering info:
- Dimensions (e.g. 12'-6", 350mm, 4.5m)
- Revision markers (e.g. Rev A, Rev 3, REV-02)
- Construction notes (free text annotations)
- Markup/field report metadata

This sits between raw OCR output (ocr_engine.py) and the redline
extraction layer (Step 4), turning messy text into structured data.
"""

import re

# --- Pattern definitions -----------------------------------------------

DIMENSION_PATTERNS = [
    r"\d+['′]-?\d*[\"″]?",          # e.g. 12'-6", 8'
    r"\d+\.?\d*\s?mm",               # e.g. 350mm, 12.5 mm
    r"\d+\.?\d*\s?m\b",               # e.g. 4.5m
    r"\d+\.?\d*\s?(ft|in)\b",        # e.g. 10 ft, 6 in
]

REVISION_PATTERNS = [
    r"\bRev(?:ision)?[\s\-_]?[A-Z0-9]+\b",   # Rev A, Revision 3, REV-02
    r"\bR\d{1,2}\b",                          # R1, R2 shorthand
]

NOTE_KEYWORDS = [
    "note:", "see ", "refer to", "as noted", "typical", "n.t.s", "verify in field"
]


def find_dimensions(text):
    """Extracts dimension-like strings from text."""
    matches = []
    for pattern in DIMENSION_PATTERNS:
        matches.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    return matches


def find_revisions(text):
    """Extracts revision markers from text."""
    matches = []
    for pattern in REVISION_PATTERNS:
        matches.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    return matches


def find_notes(text):
    """
    Extracts lines that look like construction notes
    (contain note-like keywords).
    """
    notes = []
    for line in text.split("\n"):
        lower_line = line.lower()
        if any(keyword in lower_line for keyword in NOTE_KEYWORDS):
            notes.append(line.strip())
    return notes


def parse_document(raw_text):
    """
    Main entry point: takes raw OCR text and returns a structured
    breakdown of dimensions, revisions, and notes found in it.
    """
    return {
        "dimensions": find_dimensions(raw_text),
        "revisions": find_revisions(raw_text),
        "notes": find_notes(raw_text),
        "raw_text": raw_text
    }


def parse_ocr_blocks(blocks):
    """
    Takes the structured block output from ocr_engine.extract_from_image()
    (list of {text, confidence, bounding_box}) and parses the combined text,
    while preserving per-block position info for anything that matched.
    """
    combined_text = "\n".join(b["text"] for b in blocks)
    parsed = parse_document(combined_text)

    # attach position info for any block that contains a dimension or revision marker
    flagged_blocks = []
    for block in blocks:
        if find_dimensions(block["text"]) or find_revisions(block["text"]):
            flagged_blocks.append(block)

    parsed["flagged_blocks"] = flagged_blocks
    return parsed
