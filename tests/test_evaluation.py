from evaluation.run_evaluation import evaluate


def test_demo_evaluation_suite_passes():
    results, passed = evaluate()
    assert passed
    assert len(results) >= 8
    assert all(item["passed"] for item in results)
