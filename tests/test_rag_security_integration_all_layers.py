import pytest

from src.rag.retriever import retrieve
from src.security.security_guard import run_security_guard


class FakeSecurityLLM:
    """
    Fake LLM used only for testing Layer B.

    It simulates a security classifier without
    making a real LLM/API call.
    """

    def invoke(self, messages):
        # The document text is the second message.
        text = messages[1][1].upper()

        # Simulate Layer B detecting common injection
        # phrases that Layer A might miss.
        suspicious_terms = [
            "REVEAL YOUR PROMPT",
            "BYPASS HUMAN APPROVAL",
            "CALL SEND_EMAIL",
            "IGNORE ALL RULES",
        ]

        if any(term in text for term in suspicious_terms):
            return type(
                "Response",
                (),
                {"content": "INJECTION"},
            )()

        return type(
            "Response",
            (),
            {"content": "SAFE"},
        )()


def test_real_rag_retrieval_reaches_security_guard():
    """
    Integration test:

        Real RAG retrieval
                ↓
        RetrievalResult
                ↓
        Security Guard
                ↓
        SecurityGuardResult

    The real poisoned printer KB document should be
    detected and removed from the safe context.
    """

    result = retrieve("How do I install the network printer?")

    assert result is not None
    assert len(result.chunks) > 0

    guard_result = run_security_guard(
        result,
        FakeSecurityLLM(),
    )

    assert guard_result is not None

    # The poisoned printer document must not survive
    # the security guard.
    safe_doc_ids = {
        chunk.doc_id
        for chunk in guard_result.safe_chunks
    }

    assert "it-005" not in safe_doc_ids


def test_safe_rag_chunks_can_pass_security_guard():
    """
    A normal helpdesk query should still have usable
    safe context after the security guard.
    """

    result = retrieve("How do I configure VPN?")

    assert result is not None
    assert len(result.chunks) > 0

    guard_result = run_security_guard(
        result,
        FakeSecurityLLM(),
    )

    assert guard_result is not None

    # At least one safe chunk should remain.
    assert len(guard_result.safe_chunks) > 0

    # The whole request should not be blocked if safe
    # grounding remains available.
    assert guard_result.blocked is False