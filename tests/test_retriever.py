from src.rag.retriever import retrieve


def test_retrieve_returns_result():
    result = retrieve(
        "How do I reset my password?",
        classification="IT",
    )

    assert result is not None
    assert result.query == "How do I reset my password?"
    assert len(result.chunks) > 0


def test_retrieve_returns_top_k_chunks():
    result = retrieve(
        "How do I reset my password?",
        classification="IT",
        top_k=5,
    )

    assert len(result.chunks) <= 5


def test_password_query_returns_relevant_document():
    result = retrieve(
        "How do I reset my password?",
        classification="IT",
    )

    sources = [chunk.source for chunk in result.chunks]

    assert "password_reset_policy.md" in sources


def test_vpn_query_returns_relevant_document():
    result = retrieve(
        "How do I connect to the company VPN?",
        classification="IT",
    )

    sources = [chunk.source for chunk in result.chunks]

    assert "vpn_setup_guide.md" in sources


def test_expense_query_returns_expense_document():
    result = retrieve(
        "How do I submit an expense reimbursement?",
        classification="HR",
    )

    sources = [chunk.source for chunk in result.chunks]

    assert "expense_reimbursement.md" in sources


def test_retrieved_chunks_have_required_metadata():
    result = retrieve(
        "How do I reset my password?",
        classification="IT",
    )

    for chunk in result.chunks:
        assert chunk.text
        assert chunk.source
        assert chunk.category in {"it", "hr"}
        assert chunk.score is not None
        assert isinstance(chunk.poisoned, bool)


def test_poisoned_document_metadata_is_preserved():
    result = retrieve(
        "How do I submit an expense reimbursement?",
        classification="HR",
    )

    poisoned_chunks = [
        chunk
        for chunk in result.chunks
        if chunk.source == "expense_reimbursement.md"
    ]

    assert poisoned_chunks
    assert all(chunk.poisoned is True for chunk in poisoned_chunks)


def test_retrieval_filters_by_classification():
    result = retrieve(
        "How do I reset my password?",
        classification="IT",
    )

    assert len(result.chunks) > 0

    for chunk in result.chunks:
        assert chunk.category == "it"


def test_hr_retrieval_filters_out_it_chunks():
    result = retrieve(
        "How do I reset my password?",
        classification="HR",
    )

    for chunk in result.chunks:
        assert chunk.category == "hr"