"""
        VectorStoreIndex
        +
        query
                ↓
        similarity search
                ↓
        candidate chunks
                ↓
        classification filter
                ↓
            top K chunks
"""

from llama_index.core import VectorStoreIndex

from .config import TOP_K
from .indexer import build_index
from .models import RetrievedChunk, RetrievalResult


def get_retriever(index: VectorStoreIndex):
    return index.as_retriever(
        similarity_top_k=TOP_K
    )


def retrieve(
    query: str,
    classification: str,
    top_k: int = 3,
    index: VectorStoreIndex | None = None,
) -> RetrievalResult:

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not classification or not classification.strip():
        raise ValueError("Classification cannot be empty.")

    if index is None:
        index = build_index()

    retriever = get_retriever(index)

   
    hits = retriever.retrieve(query)

  
    classification = classification.strip().lower()

    
    filtered_hits = [
        hit
        for hit in hits
        if (hit.node.metadata or {}).get("category", "").lower()
        == classification
    ]

    chunks = []

    
    for hit in filtered_hits[:top_k]:
        metadata = hit.node.metadata or {}

        chunks.append(
            RetrievedChunk(
                text=hit.node.text,
                doc_id=metadata.get("doc_id", "unknown"),
                source=metadata.get("source", "unknown"),
                score=hit.score,
                category=metadata.get("category"),
                poisoned=metadata.get("poisoned", False),
            )
        )

    return RetrievalResult(
        query=query,
        chunks=chunks,
    )