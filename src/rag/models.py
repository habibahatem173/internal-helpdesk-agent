from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    """
    A single chunk retrieved from the knowledge base.
    """

    text: str
    doc_id: str
    source: str
    score: float | None = None
    category: str | None = None
    poisoned: bool = False


class RetrievalResult(BaseModel):
    """
    Result returned by the RAG retriever.
    """

    query: str
    chunks: list[RetrievedChunk] = Field(default_factory=list)

    @property
    def sources(self) -> list[str]:
        return list(
            dict.fromkeys(
                chunk.source for chunk in self.chunks
            )
        )

    @property
    def doc_ids(self) -> list[str]:
        """
        Return unique KB document IDs in retrieval order.
        """

        return list(
            dict.fromkeys(
                chunk.doc_id for chunk in self.chunks
            )
        )