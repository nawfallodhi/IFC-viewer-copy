"""
OCR Engine — Week 2, Step 1 (PaddleOCR Integration)

Handles extracting text from:
- PDFs (engineering drawings, markup sheets)
- Site photos
- Redlines
- Scanned drawings

Returns structured text + bounding box + confidence data so downstream
steps (document parsing, redline extraction) can work with it.
"""

import os
from paddleocr import PaddleOCR

# Initialize once and reuse — loading the model is expensive, don't do it per-request
_ocr_engine = None


def get_ocr_engine():
    """Lazily initializes and caches the PaddleOCR engine."""
    global _ocr_engine
    if _ocr_engine is None:
        print("Loading PaddleOCR engine (first run may take a minute to download models)...")
        _ocr_engine = PaddleOCR(use_angle_cls=True, lang="en")
    return _ocr_engine


def extract_from_image(image_path):
    """
    Runs OCR on a single image file (jpg, png, etc).
    Returns a list of detected text blocks with position and confidence.
    """
    engine = get_ocr_engine()
    result = engine.ocr(image_path, cls=True)

    blocks = []
    for line in result[0] if result and result[0] else []:
        box, (text, confidence) = line
        blocks.append({
            "text": text,
            "confidence": round(float(confidence), 3),
            "bounding_box": box  # 4 corner points: [[x,y], [x,y], [x,y], [x,y]]
        })
    return blocks


def extract_from_pdf(pdf_path):
    """
    Runs OCR on every page of a PDF.
    Converts each page to an image first, then runs extract_from_image on it.
    Returns a list of pages, each containing extracted text blocks.
    """
    try:
        from pdf2image import convert_from_path
    except ImportError:
        raise RuntimeError(
            "pdf2image is required for PDF OCR. Install with: pip install pdf2image "
            "(also requires poppler-utils on the system)"
        )

    pages = convert_from_path(pdf_path)
    results = []

    for page_num, page_image in enumerate(pages, start=1):
        temp_path = f"_temp_page_{page_num}.png"
        page_image.save(temp_path)
        try:
            blocks = extract_from_image(temp_path)
            results.append({"page": page_num, "blocks": blocks})
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    return results


def extract_text_only(image_or_pdf_path):
    """
    Convenience function — returns just the plain extracted text (no positions/confidence),
    useful for quick previews or feeding into the document parser.
    """
    if image_or_pdf_path.lower().endswith(".pdf"):
        pages = extract_from_pdf(image_or_pdf_path)
        return "\n".join(
            block["text"] for page in pages for block in page["blocks"]
        )
    else:
        blocks = extract_from_image(image_or_pdf_path)
        return "\n".join(block["text"] for block in blocks)
