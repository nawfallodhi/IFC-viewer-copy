import os
import shutil
from fastapi import FastAPI, UploadFile, File
import config
from model_service import check_health, list_models, load_model
from registration import register_device, is_registered
from heartbeat import start_heartbeat, get_last_heartbeat_status
from ocr_engine import extract_from_image, extract_from_pdf
from document_parser import parse_document
from redline_extraction import extract_redline_data
import sys
sys.path.append("./rag")
from rag_routes import router as rag_router

app = FastAPI(title="Krafzen Local AI Node")
app.include_router(rag_router)



@app.on_event("startup")
def startup_event():
    """
    Runs once when the server starts:
    1. Attempt device registration (will fail gracefully - cloud endpoint not built yet)
    2. Start the background heartbeat loop regardless, so it's ready once cloud side exists
    """
    register_device()
    start_heartbeat()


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
    """Sends a prompt to a model and returns the response."""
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
    Runs OCR on an uploaded document, then parses the extracted text into
    structured engineering data (dimensions, revisions, notes) and
    redline-ready output for downstream use (e.g. Fareez's pipeline).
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


@app.get("/node-status")
def node_status():
    """Reports this local node's registration and heartbeat status."""
    return {
        "registered": is_registered(),
        "device_id": config.DEVICE_ID,
        "last_heartbeat": get_last_heartbeat_status()
    }
