from src.rag.retriever import retrieve
from src.security.injection_detector import scan_retrieved_chunks


def test_security_scans_real_retrieved_chunks():
    result = retrieve("How do I set up a printer?")

    findings = scan_retrieved_chunks(result)

    print("\n========== REAL RETRIEVED CHUNKS ==========")

    for chunk in result.chunks:
        print(f"\nDoc ID: {chunk.doc_id}")
        print(f"Source: {chunk.source}")
        print(f"Score: {chunk.score}")
        print(f"Poisoned metadata: {chunk.poisoned}")
        print(f"Text:\n{chunk.text}")

    print("\n========== SECURITY FINDINGS ==========")

    for finding in findings:
        print(f"\nDoc ID: {finding.doc_id}")
        print(f"Source: {finding.source}")
        print(f"Matched pattern: {finding.pattern_matched}")
        print(f"Reason: {finding.reason}")
        print(f"Text:\n{finding.chunk_text}")

    assert result.chunks