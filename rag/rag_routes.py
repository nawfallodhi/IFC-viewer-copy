"""
RAG API Routes — Week 3, Step 3

FastAPI router that exposes retrieval endpoints.
Gets mounted into main.py under the /rag prefix.

Endpoints:
- GET  /rag/search    — search a collection by query
- GET  /rag/retrieve  — retrieve a specific document by ID
- GET  /rag/context   — get formatted context string for AI prompting
- GET  /rag/status    — see what's indexed in ChromaDB
- POST /rag/index     — index an uploaded document
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(__file__))

from retrieval import search, search_all, get_context, retrieve_by_id
from knowledge_indexer import index_uploaded_pdf, index_plain_text, get_index_status

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.get("/search")
def search_endpoint(
    query: str,
    collection: str = "irc",
    n_results: int = 5
):
    """
    Searches a knowledge collection for relevant chunks.
    collection options: irc, nfpa, project_docs, engineering_docs
    """
    results = search(query, collection, n_results=n_results)
    return {
        "query": query,
        "collection": collection,
        "results": results,
        "count": len(results)
    }


@router.get("/search/all")
def search_all_endpoint(query: str, n_results: int = 3):
    """Searches across all collections at once."""
    results = search_all(query, n_results=n_results)
    return {"query": query, "results": results}


@router.get("/retrieve")
def retrieve_endpoint(doc_id: str, collection: str = "irc"):
    """Retrieves a specific document by its ID."""
    result = retrieve_by_id(doc_id, collection)
    if not result:
        raise HTTPException(status_code=404, detail=f"Document '{doc_id}' not found in '{collection}'")
    return result


@router.get("/context")
def context_endpoint(
    query: str,
    collection: str = "irc",
    n_results: int = 5
):
    """
    Returns formatted context string ready to inject into an AI prompt.
    Use this when you want to augment an AI response with compliance knowledge.
    """
    context = get_context(query, collection, n_results=n_results)
    return {
        "query": query,
        "collection": collection,
        "context": context
    }


@router.get("/status")
def status_endpoint():
    """Returns how many documents are indexed in each collection."""
    return get_index_status()


@router.post("/index/text")
def index_text_endpoint(
    text: str,
    doc_id: str,
    collection: str = "project_docs"
):
    """Indexes a plain text string into a collection."""
    index_plain_text(text, doc_id, collection_name=collection)
    return {"status": "indexed", "doc_id": doc_id, "collection": collection}
