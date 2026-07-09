"""
ChromaDB Setup — Week 3, Step 1

Sets up and manages the local vector database.
ChromaDB stores text as embeddings (mathematical representations)
so AI can search by meaning rather than exact keywords.

Data is stored locally in a ./chroma_data folder — nothing leaves the machine.
"""

import chromadb
from chromadb.config import Settings

# Where ChromaDB stores its data on disk
CHROMA_PATH = "./chroma_data"

_client = None


def get_client():
    """Returns a persistent ChromaDB client (creates it once, reuses it)."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        print(f"ChromaDB initialized at {CHROMA_PATH}")
    return _client


def get_collection(name: str):
    """
    Gets or creates a named collection (like a table in a regular database).
    Collections we use:
    - 'irc' for IRC compliance rules
    - 'nfpa' for NFPA fire codes
    - 'project_docs' for uploaded project documents
    - 'engineering_docs' for general engineering references
    """
    client = get_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"}  # cosine similarity = best for text search
    )


def list_collections():
    """Lists all collections currently in ChromaDB."""
    client = get_client()
    return [col.name for col in client.list_collections()]


def delete_collection(name: str):
    """Deletes a collection and all its data."""
    client = get_client()
    client.delete_collection(name)
    print(f"Deleted collection: {name}")


def get_collection_count(name: str):
    """Returns how many documents are stored in a collection."""
    collection = get_collection(name)
    return collection.count()


if __name__ == "__main__":
    print("Setting up ChromaDB...")
    for name in ["irc", "nfpa", "project_docs", "engineering_docs"]:
        get_collection(name)
        print(f"Collection ready: {name}")
    print("ChromaDB setup complete!")
    print("Collections:", list_collections())
