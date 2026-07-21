"""
Embedding Pipeline — Week 3, Step 2

Converts documents (IRC, NFPA, engineering docs) into vector embeddings
and stores them in ChromaDB so they can be searched by meaning.

How it works:
1. Take a document (JSON rule, PDF text, etc.)
2. Split it into chunks (one rule/section per chunk)
3. Convert each chunk to a vector using Ollama's embedding model
4. Store the vector + original text in ChromaDB

Uses nomic-embed-text via Ollama (already installed in Week 1) —
no external APIs needed, everything runs locally.
"""

import json
import os
import time
import logging
import requests
from typing import List, Dict, Optional
from chroma_setup import get_collection

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"  # installed in Week 1
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds between retries


def get_embedding(text: str, retries: int = MAX_RETRIES) -> Optional[List[float]]:
    """
    Converts a piece of text into a vector embedding using Ollama.
    Retries up to MAX_RETRIES times if Ollama is slow or temporarily unavailable.
    Returns None if all retries fail.
    """
    for attempt in range(1, retries + 1):
        try:
            response = requests.post(
                f"{OLLAMA_URL}/api/embeddings",
                json={"model": EMBED_MODEL, "prompt": text},
                timeout=30
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except requests.exceptions.Timeout:
            logger.warning(f"Embedding request timed out (attempt {attempt}/{retries})")
        except requests.exceptions.ConnectionError:
            logger.warning(f"Could not reach Ollama (attempt {attempt}/{retries}) — is it running?")
        except Exception as e:
            logger.error(f"Unexpected error getting embedding: {e}")
            return None

        if attempt < retries:
            time.sleep(RETRY_DELAY)

    logger.error(f"Failed to get embedding after {retries} attempts")
    return None


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Splits long text into overlapping chunks.
    overlap ensures context isn't lost at chunk boundaries.
    """
    words = text.split()
    if not words:
        return []
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


def index_json_dataset(
    json_path: str,
    collection_name: str,
    content_field: str = "content",
    skip_existing: bool = True
):
    """
    Indexes a JSON dataset (like Ben's IRC/NFPA data) into ChromaDB.

    Expects JSON as a list of objects like:
    [
        {
            "id": "IRC-R302.1",
            "section": "R302.1",
            "title": "Exterior Walls",
            "content": "the actual rule text here",
            "source": "IRC"
        },
        ...
    ]

    content_field: which field contains the text to embed (default: "content")
    skip_existing: if True, skips entries already in ChromaDB (safe to re-run)
    """
    if not os.path.exists(json_path):
        logger.error(f"File not found: {json_path}")
        return False

    collection = get_collection(collection_name)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        data = [data]

    logger.info(f"Indexing {len(data)} entries into '{collection_name}'...")

    success_count = 0
    skip_count = 0
    fail_count = 0

    for i, entry in enumerate(data):
        text = entry.get(content_field, "").strip()
        if not text:
            logger.warning(f"Entry {i} has no content in field '{content_field}', skipping")
            skip_count += 1
            continue

        doc_id = str(entry.get("id", f"{collection_name}-{i}"))
        metadata = {k: str(v) for k, v in entry.items() if k != content_field and v is not None}

        # skip if already indexed
        if skip_existing:
            try:
                existing = collection.get(ids=[doc_id])
                if existing["ids"]:
                    skip_count += 1
                    continue
            except Exception:
                pass

        embedding = get_embedding(text)
        if embedding is None:
            logger.error(f"Skipping entry {doc_id} — could not generate embedding")
            fail_count += 1
            continue

        try:
            collection.add(
                ids=[doc_id],
                embeddings=[embedding],
                documents=[text],
                metadatas=[metadata]
            )
            success_count += 1
        except Exception as e:
            logger.error(f"Failed to add entry {doc_id} to ChromaDB: {e}")
            fail_count += 1

        if (i + 1) % 10 == 0:
            logger.info(f"  Progress: {i + 1}/{len(data)} entries processed")

    logger.info(
        f"Done indexing '{collection_name}': "
        f"{success_count} added, {skip_count} skipped, {fail_count} failed"
    )
    return fail_count == 0


def index_text(
    text: str,
    doc_id: str,
    collection_name: str,
    metadata: Dict = None
):
    """
    Indexes a single piece of text into ChromaDB.
    Used for uploaded PDFs and project documents.
    Automatically chunks long text.
    """
    collection = get_collection(collection_name)
    chunks = chunk_text(text)

    if not chunks:
        logger.warning(f"No content to index for doc_id '{doc_id}'")
        return False

    success = 0
    for i, chunk in enumerate(chunks):
        chunk_id = f"{doc_id}-chunk-{i}"
        embedding = get_embedding(chunk)
        if embedding is None:
            logger.warning(f"Skipping chunk {i} of '{doc_id}' — embedding failed")
            continue
        collection.add(
            ids=[chunk_id],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{**(metadata or {}), "chunk": str(i), "source_id": doc_id}]
        )
        success += 1

    logger.info(f"Indexed '{doc_id}': {success}/{len(chunks)} chunks into '{collection_name}'")
    return True


def index_pdf_text(extracted_text: str, filename: str, collection_name: str = "project_docs"):
    """
    Convenience function — takes text already extracted by OCR (Week 2)
    and indexes it into ChromaDB. Bridges OCR pipeline → RAG pipeline.
    """
    return index_text(
        text=extracted_text,
        doc_id=filename,
        collection_name=collection_name,
        metadata={"filename": filename, "type": "uploaded_pdf"}
    )