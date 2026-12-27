"""Run deterministic end-to-end checks against the demo agent."""
from __future__ import annotations

import json
import os
from pathlib import Path


def evaluate() -> tuple[list[dict], bool]:
    os.environ["LLM_PROVIDER"] = "demo"
    from app.config import get_settings
    get_settings.cache_clear()
    from app.agent.runtime import run_agent

    cases_path = Path(__file__).with_name("cases.json")
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    results = []
    all_passed = True

    for case in cases:
        answer, tool_calls, provider, model = run_agent(case["message"])
        actual_tools = [call.name for call in tool_calls]
        failures = []
        if actual_tools != case["expected_tools"]:
            failures.append(f"tools expected {case['expected_tools']}, got {actual_tools}")
        lower_answer = answer.lower()
        for expected in case.get("answer_contains", []):
            if expected.lower() not in lower_answer:
                failures.append(f"answer missing expected text: {expected!r}")
        passed = not failures
        all_passed = all_passed and passed
        results.append({
            "id": case["id"],
            "passed": passed,
            "provider": provider,
            "model": model,
            "tools": actual_tools,
            "failures": failures,
        })

    return results, all_passed


def main() -> int:
    results, passed = evaluate()
    summary = {
        "cases": len(results),
        "passed": sum(item["passed"] for item in results),
        "failed": sum(not item["passed"] for item in results),
        "pass_rate": round(sum(item["passed"] for item in results) / len(results), 3) if results else 0.0,
        "results": results,
        "note": "Deterministic demo evaluation; not a model-quality or production-security certification.",
    }
    print(json.dumps(summary, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
