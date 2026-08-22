from pydantic import BaseModel, Field
from typing import Literal

from src.rag.models import RetrievedChunk


class SecurityFinding(BaseModel):
    """A single security issue detected in retrieved content"""

    doc_id: str
    source: str
    chunk_text: str
    reason: str
    pattern_matched: str | None = None


    
    
class SecurityGuardResult(BaseModel):
    """
    Final result returned by the Security Guard.
    """

    safe_chunks: list[RetrievedChunk] = Field(default_factory=list)
    findings: list[SecurityFinding] = Field(default_factory=list)
    blocked: bool = False
    block_reason: str | None = None   
    
    
    
class AllowListResult(BaseModel):
    """Result of the least-privilege authorization check."""

    allowed: bool
    action: str
    recipient: str
    reason: str    
     