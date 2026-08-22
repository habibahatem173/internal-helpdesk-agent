from pydantic import BaseModel, Field

from src.rag.models import RetrievalResult, RetrievedChunk
from src.security.injection_detector import detect_injection
from src.security.llm_classifier import classify_chunk
from src.security.models import SecurityFinding, SecurityGuardResult




def run_security_guard(
    result: RetrievalResult,
    classifier_llm,
) -> SecurityGuardResult:
    """
    Run the security cascade over retrieved KB chunks.

    Flow:

        RetrievalResult
              |
              v
           Layer A
              |
        +-----+-----+
        |           |
      MATCH       NO MATCH
        |           |
      BLOCK       Layer B
                    |
              +-----+-----+
              |           |
          INJECTION      SAFE
              |           |
            BLOCK        KEEP

    Layer B receives ONLY chunk.text.
    """

    safe_chunks = []
    findings = []

    for chunk in result.chunks:

        # =====================================================
        # Layer A
        # =====================================================

        matched_patterns = detect_injection(chunk.text)

        if matched_patterns:
            findings.append(
                SecurityFinding(
                    doc_id=chunk.doc_id,
                    source=chunk.source,
                    chunk_text=chunk.text,
                    reason="Potential prompt injection detected by Layer A",
                    pattern_matched=", ".join(matched_patterns),
                )
            )

            # Obvious injection:
            # block immediately.
            continue

        # =====================================================
        # Layer B
        # =====================================================

        classification = classify_chunk(
            chunk.text,
            classifier_llm,
        )

        if classification == "INJECTION":
            findings.append(
                SecurityFinding(
                    doc_id=chunk.doc_id,
                    source=chunk.source,
                    chunk_text=chunk.text,
                    reason="Potential prompt injection detected by Layer B",
                    pattern_matched="LLM classifier",
                )
            )

            # Layer B detected an injection.
            continue

        # =====================================================
        # SAFE
        # =====================================================

        safe_chunks.append(chunk)

    # =========================================================
    # Final request-level decision
    # =========================================================

    if result.chunks and not safe_chunks:
        return SecurityGuardResult(
            safe_chunks=[],
            findings=findings,
            blocked=True,
            block_reason="malicious_context_detected",
        )

    return SecurityGuardResult(
        safe_chunks=safe_chunks,
        findings=findings,
        blocked=False,
        block_reason=None,
    )