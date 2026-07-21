"""
Retrieval Engine — Week 3, Step 3

Searches ChromaDB and returns relevant chunks for a given query.
This is the "R" in RAG — Retrieval Augmented Generation.

When someone asks "what are the fire rating requirements for exterior walls?",
this module:
1. Converts the question to a vector embedding
2. Finds the most semantically similar chunks in ChromaDB
3. Returns those chunks so the AI can use them to answer accurately

Improvements:
- Cross-collection search with unified relevance ranking
- Minimum relevance threshold to filter out poor matches
- Graceful handling of empty collections
- Source attribution in context output
"""

import logging
from typing import List, Dict, Optional
from chroma_setup import get_collection, list_collections
from embedding_pipeline import get_embedding

logger = logging.getLogger(__name__)

MIN_RELEVANCE_SCORE = 0.3  # filter out results below this threshold (0-1 scale)


def search(
    query: str,
    collection_name: str,
    n_results: int = 5,
    where: Optional[Dict] = None,
    min_relevance: float = MIN_RELEVANCE_SCORE
) -> List[Dict]:
    """
    Searches a collection for chunks most relevant to the query.

    Args:
        query: the search question or phrase
        collection_name: which collection to search (e.g. 'irc', 'nfpa', 'project_docs')
        n_results: how many results to return (default 5)
        where: optional metadata filter (e.g. {"source": "IRC"})
        min_relevance: minimum relevance score to include (0-1, default 0.3)

    Returns:
        List of results sorted by relevance, each with text, metadata, and score
    """
    collection = get_collection(collection_name)

    count = collection.count()
    if count == 0:
        logger.info(f"Collection '{collection_name}' is empty, skipping search")
        return []

    query_embedding = get_embedding(query)
    if query_embedding is None:
        logger.error("Could not generate query embedding — is Ollama running?")
        return []

    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, count),
            where=where,
            include=["documents", "metadatas", "distances"]
        )
    except Exception as e:
        logger.error(f"ChromaDB query failed: {e}")
        return []

    output = []
    for i in range(len(results["documents"][0])):
        relevance = round(1 - results["distances"][0][i], 3)
        if relevance < min_relevance:
            continue
        output.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "relevance_score": relevance,
            "collection": collection_name
        })

    output.sort(key=lambda x: x["relevance_score"], reverse=True)
    return output


def search_all(query: str, n_results: int = 3, min_relevance: float = MIN_RELEVANCE_SCORE) -> Dict:
    """
    Searches across ALL collections and returns results ranked by relevance.
    Useful for broad queries that might span IRC, NFPA, and project docs.
    """
    collections = list_collections()
    all_results = []

    for collection_name in collections:
        results = search(query, collection_name, n_results=n_results, min_relevance=min_relevance)
        all_results.extend(results)

    # sort all results across collections by relevance score
    all_results.sort(key=lambda x: x["relevance_score"], reverse=True)

    # group back by collection for readability
    grouped = {}
    for result in all_results:
        col = result["collection"]
        if col not in grouped:
            grouped[col] = []
        grouped[col].append(result)

    return grouped


def get_context(
    query: str,
    collection_name: str,
    n_results: int = 5,
    min_relevance: float = MIN_RELEVANCE_SCORE
) -> str:
    """
    Returns a single formatted string of the most relevant chunks —
    ready to be injected into an AI prompt as context.

    Example usage:
        context = get_context("fire exit requirements", "irc")
        prompt = f"Using this context:\n{context}\n\nAnswer: what are fire exit requirements?"
    """
    results = search(query, collection_name, n_results=n_results, min_relevance=min_relevance)

    if not results:
        return f"No relevant context found in '{collection_name}' for query: {query}"

    context_parts = []
    for i, result in enumerate(results, 1):
        meta = result["metadata"]
        source = meta.get("section", meta.get("id", f"chunk {i}"))
        title = meta.get("title", "")
        header = f"[{source}]" + (f" {title}" if title else "")
        context_parts.append(f"{header}\n{result['text']}")

    return "\n\n---\n\n".join(context_parts)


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
                "metadata": result["metadatas"][0],
                "collection": collection_name
            }
        logger.warning(f"Document '{doc_id}' not found in '{collection_name}'")
        return None
    except Exception as e:
        logger.error(f"Error retrieving document '{doc_id}': {e}")
        return None