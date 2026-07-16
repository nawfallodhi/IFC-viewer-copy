"""
Krafzen Local AI Node — Main FastAPI Application

Exposes all local AI processing endpoints:
- Health & model management (Ollama)
- OCR & document processing (PaddleOCR)
- RAG retrieval (ChromaDB)
- Hybrid routing (local vs cloud dispatcher)

Node registration, heartbeat and auth are handled by the agent/ layer (Nawfal).
This service focuses purely on AI processing.
"""

import os
import sys
import shutil
from fastapi import FastAPI, UploadFile, File

# Add parent directory so we can import from sibling folders
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model_service import check_health, list_models, load_model
from ocr_engine import extract_from_image, extract_from_pdf
from document_parser import parse_document
from redline_extraction import extract_redline_data

# Import routers from RAG and routing layers
from rag.rag_routes import router as rag_router
from routing.routing_routes import router as routing_router

app = FastAPI(title="Krafzen Local AI Node")

# Mount routers
app.include_router(rag_router)
app.include_router(routing_router)


@app.get("/health")
def health():
    """Reports whether Ollama is running."""
    return {"ollama_running": check_health()}


@app.get("/models")
def models():
    """Lists all models available in Ollama."""
    return list_models()


@app.post("/chat")
def chat(prompt: str, model: str = "llama3"):
    """Sends a prompt to a local Ollama model and returns the response."""
    return load_model(model, prompt)


@app.post("/process")
def process(text: str):
    """Placeholder for general document/text processing logic."""
    return {"status": "received", "input_length": len(text)}


@app.post("/ocr")
async def ocr(file: UploadFile = File(...)):
    """
    Runs OCR on an uploaded file (image or PDF).
    Returns extracted text blocks with position and confidence.
    """
    temp_path = f"_upload_{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        if file.filename.lower().endswith(".pdf"):
            result = extract_from_pdf(temp_path)
        else:
            result = extract_from_image(temp_path)
        return {"filename": file.filename, "result": result}
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/documents")
async def documents(file: UploadFile = File(...)):
    """
    Runs OCR then parses extracted text into structured engineering data
    (dimensions, revisions, notes, annotations) for Fareez's redline pipeline.
    """
    temp_path = f"_upload_{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        if file.filename.lower().endswith(".pdf"):
            pages = extract_from_pdf(temp_path)
            all_blocks = [block for page in pages for block in page["blocks"]]
        else:
            all_blocks = extract_from_image(temp_path)

        redline_data = extract_redline_data(all_blocks, source_filename=file.filename)
        return redline_data
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)