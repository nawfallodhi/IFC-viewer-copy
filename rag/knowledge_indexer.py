"""
Knowledge Indexer — Week 3, Step 4

Handles indexing of different document types into ChromaDB:
- Uploaded PDFs (via OCR pipeline from Week 2)
- JSON compliance datasets (Ben's IRC/NFPA data)
- Plain text documents

This is the entry point that ties OCR (Week 2) → RAG (Week 3) together.
"""

import os
import json
from embedding_pipeline import index_json_dataset, index_pdf_text, index_text
from chroma_setup import get_collection_count, list_collections


def index_compliance_dataset(file_path: str, source: str, content_field: str = "content"):
    """
    Indexes a compliance JSON dataset (IRC or NFPA) into its own collection.

    Args:
        file_path: path to the JSON file
        source: 'irc' or 'nfpa' — determines which collection it goes into
        content_field: the JSON field containing the rule text (default: 'content')
                      change this if Ben's field is named differently
    """
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return False

    collection_name = source.lower()
    index_json_dataset(file_path, collection_name, content_field=content_field)
    count = get_collection_count(collection_name)
    print(f"{source.upper()} dataset indexed. Total entries in '{collection_name}': {count}")
    return True


def index_uploaded_pdf(ocr_text: str, filename: str):
    """
    Takes OCR-extracted text from Week 2 pipeline and indexes it
    into the project_docs collection for retrieval.
    """
    index_pdf_text(ocr_text, filename, collection_name="project_docs")
    print(f"PDF '{filename}' indexed into project_docs")
    return True


def index_plain_text(text: str, doc_id: str, collection_name: str = "engineering_docs", metadata: dict = None):
    """Indexes any plain text string into a specified collection."""
    index_text(text, doc_id, collection_name, metadata=metadata)
    return True


def get_index_status():
    """Returns a summary of what's currently indexed in ChromaDB."""
    collections = list_collections()
    status = {}
    for name in collections:
        status[name] = get_collection_count(name)
    return status
