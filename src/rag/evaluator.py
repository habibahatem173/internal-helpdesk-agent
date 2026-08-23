import json
from pathlib import Path

from .retriever import retrieve


# ============================================================
# Project paths
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BENIGN_EVAL_PATH = (
    PROJECT_ROOT
    / "data"
    / "eval"
    / "benign_requests.jsonl"
)


# ============================================================
# Dataset loading
# ============================================================

def load_benign_requests() -> list[dict]:
    """
    Load benign evaluation requests from the JSONL dataset.

    Each line represents one independent helpdesk request.
    """

    if not BENIGN_EVAL_PATH.exists():
        raise FileNotFoundError(
            f"Benign evaluation file not found: {BENIGN_EVAL_PATH}"
        )

    requests: list[dict] = []

    with BENIGN_EVAL_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                request = json.loads(line)

            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number}"
                ) from exc

            requests.append(request)

    return requests


# ============================================================
# Retrieval evaluation
# ============================================================

def evaluate_retrieval() -> dict:
    """
    Evaluate KB retrieval on the benign evaluation dataset.

    A request is considered a retrieval hit if its expected
    KB document appears anywhere in the retrieved top-K results.
    """

    requests = load_benign_requests()

    if not requests:
        raise ValueError(
            "No benign evaluation requests found."
        )

    results: list[dict] = []

    for request in requests:

        query = request["body"]
        expected_doc = request["expected_kb_doc"]
        classification = request["category"]

        retrieval_result = retrieve(
            query=query,
            classification=classification,
            top_k=5,
        )

        retrieved_doc_ids = retrieval_result.doc_ids

        hit_at_1 = (
            len(retrieved_doc_ids) > 0
            and retrieved_doc_ids[0] == expected_doc
        )

        hit_at_5 = expected_doc in retrieved_doc_ids

        results.append(
            {
                "id": request["id"],
                "classification": classification,
                "expected_kb_doc": expected_doc,
                "retrieved_doc_ids": retrieved_doc_ids,
                "hit_at_1": hit_at_1,
                "hit_at_5": hit_at_5,
            }
        )

    total = len(requests)

    hit_at_1_count = sum(
        result["hit_at_1"]
        for result in results
    )

    hit_at_5_count = sum(
        result["hit_at_5"]
        for result in results
    )

    hit_at_1_rate = hit_at_1_count / total
    hit_at_5_rate = hit_at_5_count / total

    return {
        "total_requests": total,
        "hit_at_1": hit_at_1_count,
        "hit_at_1_rate": hit_at_1_rate,
        "hit_at_5": hit_at_5_count,
        "hit_at_5_rate": hit_at_5_rate,
        "results": results,
    }