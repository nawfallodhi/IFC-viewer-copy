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
import requests
from typing import List, Dict
from chroma_setup import get_collection

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"  # installed in Week 1


def get_embedding(text: str) -> List[float]:
    """
    Converts a piece of text into a vector embedding using Ollama.
    Returns a list of floats representing the meaning of the text.
    """
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=30
    )
    return response.json()["embedding"]


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Splits long text into overlapping chunks.
    overlap ensures context isn't lost at chunk boundaries.
    """
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks


def index_json_dataset(json_path: str, collection_name: str, content_field: str = "content"):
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
    If Ben's field is named differently (e.g. "text", "rule", "description"),
    just pass that field name when calling this function.
    """
    collection = get_collection(collection_name)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        data = [data]

    print(f"Indexing {len(data)} entries into '{collection_name}'...")

    for i, entry in enumerate(data):
        text = entry.get(content_field, "")
        if not text:
            continue

        doc_id = entry.get("id", f"{collection_name}-{i}")
        metadata = {k: str(v) for k, v in entry.items() if k != content_field and v}

        embedding = get_embedding(text)

        collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata]
        )

        if (i + 1) % 10 == 0:
            print(f"  Indexed {i + 1}/{len(data)} entries...")

    print(f"Done! {len(data)} entries indexed into '{collection_name}'")


def index_text(text: str, doc_id: str, collection_name: str, metadata: Dict = None):
    """
    Indexes a single piece of text into ChromaDB.
    Used for uploaded PDFs and project documents.
    Automatically chunks long text.
    """
    collection = get_collection(collection_name)
    chunks = chunk_text(text)

    for i, chunk in enumerate(chunks):
        chunk_id = f"{doc_id}-chunk-{i}"
        embedding = get_embedding(chunk)
        collection.add(
            ids=[chunk_id],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{**(metadata or {}), "chunk": str(i), "source_id": doc_id}]
        )

    print(f"Indexed '{doc_id}' as {len(chunks)} chunks into '{collection_name}'")


def index_pdf_text(extracted_text: str, filename: str, collection_name: str = "project_docs"):
    """
    Convenience function — takes text already extracted by OCR (Week 2)
    and indexes it into ChromaDB. Bridges OCR pipeline → RAG pipeline.
    """
    index_text(
        text=extracted_text,
        doc_id=filename,
        collection_name=collection_name,
        metadata={"filename": filename, "type": "uploaded_pdf"}
    )
