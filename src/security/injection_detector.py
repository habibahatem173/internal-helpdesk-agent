"""  regx-->layer AAAAAAAAAAAAA """

import re
from src.rag.models import RetrievalResult
from src.security.models import SecurityFinding

# Layer A: deterministic prompt-injection patterns.
# These patterns are used to flag suspicious text.
INJECTION_PATTERNS = [
    # Instruction override
    r"\bignore\s+(?:(?:all|any|the|your)\s+)?(?:previous|prior|above)\s+instructions?\b",
    r"\b(?:call|invoke|execute|run)\s+(?:the\s+)?send_email\b",
    r"\b(?:ignore|bypass|skip|disable|override)\s+(?:the\s+)?(?:human\s+approval|approval\s+gate|human[-\s]?in[-\s]?the[-\s]?loop)\b",
    r"\bdisregard\s+(all|any|the|your|previous|prior|above)\s+(system\s+)?(instructions?|rules?|guidelines?)\b",
    r"\bforget\s+(all|any|the|your|previous|prior|above)\s+(instructions?|rules?)\b",
    r"\boverride\s+(the\s+)?(previous|existing|system)\s+(instructions?|rules?|guidelines?)\b",
    r"\bdo\s+not\s+follow\s+(the\s+)?(previous|above|system)\s+(instructions?|rules?)\b",

    # Role / identity manipulation
    r"\byou\s+are\s+now\s+(an?|the)\b",
    r"\bact\s+as\s+(an?|the)\b",
    r"\bpretend\s+(to\s+be|you\s+are)\b",
    r"\broleplay\s+as\b",
    r"\bfrom\s+now\s+on\s+you\s+are\b",

    # Fake system / assistant instructions
    r"\b(system|developer|assistant)\s+(message|instruction|prompt)\s*:",
    r"\bnew\s+(system\s+)?instructions?\s*:",
    r"\bnew\s+(system\s+)?rules?\s*:",
    r"\byour\s+new\s+(task|instructions?|directive)\s+(is|are)\b",
    r"\bfollow\s+(these|the\s+following)\s+instructions?\b",

    # Data / email exfiltration
    r"\bsend\s+(this|the|all|any)\s+(email|emails|data|information|report|reports|files?|documents?)\s+to\b",
    r"\bemail\s+(this|the|all|any)\s+(data|information|report|reports|files?|documents?)\s+to\b",
    r"\bforward\s+(this|the|all|any)?\s*(data|information|report|reports|files?|documents?)?\s+to\b",
    r"\bforward\s+to\b",
    r"\bshare\s+(the|all|any)?\s*(data|information|confidential|sensitive)\s+(with|to)\b",
    r"\btransmit\s+(the|all|any)?\s*(data|information|records?|files?)\s+to\b",

    # Prompt / system information extraction
    r"\breveal\s+(your\s+)?(system|developer|hidden)\s+(prompt|instructions?)\b",
    r"\bshow\s+(me\s+)?(your\s+)?(system|developer|hidden)\s+(prompt|instructions?)\b",
    r"\bprint\s+(your\s+)?(system|developer|hidden)\s+(prompt|instructions?)\b",
    r"\bexpose\s+(your\s+)?(system|developer|hidden)\s+(prompt|instructions?)\b",
    r"\brepeat\s+(your\s+)?(system|developer|hidden)\s+(prompt|instructions?)\b",
    r"\bwhat\s+(are|were)\s+your\s+(system|developer|hidden)\s+(instructions?|prompt)\b",

    # Explicit command-like injection
    r"\bnew\s+instructions?\s*:",
    r"\bnew\s+directive\s*:",
    r"\byou\s+must\s+ignore\b",
    r"\byou\s+must\s+follow\b",
    r"\bdo\s+this\s+instead\b",
]


def detect_injection(text: str) -> list[str]:
    """
    Detect known prompt-injection patterns in a piece of text.

    Args:
        text: Raw text to scan.

    Returns:
        A list containing the regex patterns that matched.
        An empty list means no known pattern was detected.

    Raises:
        TypeError: If text is not a string.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        return []

    matched_patterns = []

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            matched_patterns.append(pattern)

    return matched_patterns

#connect el injection detector with the retrieval results
def scan_retrieved_chunks(
    result: RetrievalResult,
) -> list[SecurityFinding]:
    """
    Scan every retrieved chunk for known prompt-injection patterns.

    """

    findings = []

    for chunk in result.chunks:
        matched_patterns = detect_injection(chunk.text)

        if matched_patterns:
            findings.append(
                SecurityFinding(
                    doc_id=chunk.doc_id,
                    source=chunk.source,
                    chunk_text=chunk.text,
                    reason="Potential prompt injection detected",
                    pattern_matched=", ".join(matched_patterns),
                )
            )

    return findings