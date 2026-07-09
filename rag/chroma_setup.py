"""
ChromaDB Setup — Week 3, Step 1

Sets up and manages the local vector database.
ChromaDB stores text as embeddings (mathematical representations)
so AI can search by meaning rather than exact keywords.

Data is stored locally in a ./chroma_data folder — nothing leaves the machine.

Improvements:
- Collection health checks
- Detailed stats per collection
- Reset utility for development/testing
"""

import logging
import chromadb

logger = logging.getLogger(__name__)

CHROMA_PATH = "./chroma_data"

# All known collections in the system
KNOWN_COLLECTIONS = ["irc", "nfpa", "project_docs", "engineering_docs"]

_client = None


def get_client():
    """Returns a persistent ChromaDB client (creates it once, reuses it)."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        logger.info(f"ChromaDB initialized at {CHROMA_PATH}")
    return _client


def get_collection(name: str):
    """
    Gets or creates a named collection.
    Collections:
    - 'irc' — IRC compliance rules (Ben's dataset)
    - 'nfpa' — NFPA fire codes (Ben's dataset)
    - 'project_docs' — uploaded project documents
    - 'engineering_docs' — general engineering references
    """
    client = get_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"}
    )


def list_collections():
    """Lists all collections currently in ChromaDB."""
    client = get_client()
    return [col.name for col in client.list_collections()]


def get_collection_count(name: str) -> int:
    """Returns how many documents are stored in a collection."""
    try:
        collection = get_collection(name)
        return collection.count()
    except Exception as e:
        logger.error(f"Could not get count for '{name}': {e}")
        return 0


def get_collection_stats() -> dict:
    """
    Returns detailed stats for all known collections.
    Useful for the /rag/status endpoint and health monitoring.
    """
    stats = {}
    for name in KNOWN_COLLECTIONS:
        count = get_collection_count(name)
        stats[name] = {
            "document_count": count,
            "status": "ready" if count > 0 else "empty"
        }
    return stats


def check_health() -> dict:
    """
    Checks if ChromaDB is running and accessible.
    Returns a health report for all collections.
    """
    try:
        client = get_client()
        collections = list_collections()
        return {
            "status": "healthy",
            "chroma_path": CHROMA_PATH,
            "collections": collections,
            "collection_count": len(collections)
        }
    except Exception as e:
        logger.error(f"ChromaDB health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


def delete_collection(name: str):
    """Deletes a collection and all its data."""
    client = get_client()
    client.delete_collection(name)
    logger.info(f"Deleted collection: {name}")


def reset_collection(name: str):
    """
    Clears all data from a collection without deleting it.
    Useful for re-indexing when Ben updates his datasets.
    """
    client = get_client()
    client.delete_collection(name)
    get_collection(name)  # recreate empty
    logger.info(f"Reset collection: {name}")


def initialize_all_collections():
    """Creates all known collections upfront so they're ready to use."""
    for name in KNOWN_COLLECTIONS:
        get_collection(name)
        logger.info(f"Collection ready: {name}")
    logger.info("All ChromaDB collections initialized")


if __name__ == "__main__":
    initialize_all_collections()
    print("Health:", check_health())
    print("Stats:", get_collection_stats())