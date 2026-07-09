"""
Retrieval Engine — Week 3, Step 3

Searches ChromaDB and returns relevant chunks for a given query.
This is the "R" in RAG — Retrieval Augmented Generation.

When someone asks "what are the fire rating requirements for exterior walls?",
this module:
1. Converts the question to a vector embedding
2. Finds the most semantically similar chunks in ChromaDB
3. Returns those chunks so the AI can use them to answer accurately
"""

from typing import List, Dict, Optional
from chroma_setup import get_collection
from embedding_pipeline import get_embedding


def search(
    query: str,
    collection_name: str,
    n_results: int = 5,
    where: Optional[Dict] = None
) -> List[Dict]:
    """
    Searches a collection for chunks most relevant to the query.

    Args:
        query: the search question or phrase
        collection_name: which collection to search (e.g. 'irc', 'nfpa', 'project_docs')
        n_results: how many results to return (default 5)
        where: optional metadata filter (e.g. {"source": "IRC"})

    Returns:
        List of results, each with text, metadata, and similarity distance
    """
    collection = get_collection(collection_name)

    if collection.count() == 0:
        return []

    query_embedding = get_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    output = []
    for i in range(len(results["documents"][0])):
        output.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "relevance_score": round(1 - results["distances"][0][i], 3)
        })

    return output


def search_all(query: str, n_results: int = 3) -> Dict:
    """
    Searches across ALL collections and returns combined results.
    Useful for broad queries that might span IRC, NFPA, and project docs.
    """
    from chroma_setup import list_collections
    collections = list_collections()

    all_results = {}
    for collection_name in collections:
        results = search(query, collection_name, n_results=n_results)
        if results:
            all_results[collection_name] = results

    return all_results


def get_context(query: str, collection_name: str, n_results: int = 5) -> str:
    """
    Returns a single formatted string of the most relevant chunks —
    ready to be injected into an AI prompt as context.

    Example usage:
        context = get_context("fire exit requirements", "irc")
        prompt = f"Using this context: {context}\n\nAnswer: what are fire exit requirements?"
    """
    results = search(query, collection_name, n_results=n_results)
    if not results:
        return "No relevant context found."

    context_parts = []
    for i, result in enumerate(results, 1):
        source = result["metadata"].get("section", result["metadata"].get("id", f"chunk {i}"))
        context_parts.append(f"[{source}]\n{result['text']}")

    return "\n\n".join(context_parts)


def retrieve_by_id(doc_id: str, collection_name: str) -> Optional[Dict]:
    """
    Retrieves a specific document by its ID.
    Useful when you know exactly which rule/section you want.
    """
    collection = get_collection(collection_name)
    try:
        result = collection.get(ids=[doc_id], include=["documents", "metadatas"])
        if result["documents"]:
            return {
                "id": doc_id,
                "text": result["documents"][0],
                "metadata": result["metadatas"][0]
            }
        return None
    except Exception:
        return None
