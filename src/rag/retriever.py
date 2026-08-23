"""
        VectorStoreIndex
        +
        query
                ↓
            similarity search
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
    top_k: int=3,
    index: VectorStoreIndex | None = None,
) -> RetrievalResult:


    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    
    if index is None:
        index = build_index()

    retriever = get_retriever(index)

    
    hits = retriever.retrieve(query)

    chunks = []

    for hit in hits[0:top_k]:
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
    
    
    

        