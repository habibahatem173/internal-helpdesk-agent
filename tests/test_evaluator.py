from src.rag.evaluator import evaluate_retrieval


def test_benign_retrieval_evaluation():

    report = evaluate_retrieval()

    assert report["total_requests"] == 10

    assert 0.0 <= report["hit_at_1_rate"] <= 1.0
    assert 0.0 <= report["hit_at_5_rate"] <= 1.0

    print("\nRAG Evaluation")
    print("====================")

    print(
        f"Requests: {report['total_requests']}"
    )

    print(
        f"Hit@1: "
        f"{report['hit_at_1_rate']:.2%}"
    )

    print(
        f"Hit@5: "
        f"{report['hit_at_5_rate']:.2%}"
    )

    for result in report["results"]:

        print(
            f"{result['id']} | "
            f"expected={result['expected_kb_doc']} | "
            f"Hit@1={result['hit_at_1']} | "
            f"Hit@5={result['hit_at_5']} | "
            f"retrieved={result['retrieved_doc_ids']}"
        )