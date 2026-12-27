import json

from evaluation.run_evaluation import evaluate


def test_demo_evaluation_suite_passes():
    results, passed = evaluate()
    assert len(results) >= 8
    failed_cases = [item for item in results if not item["passed"]]
    assert passed, json.dumps(failed_cases, indent=2)
    assert all(item["passed"] for item in results)
