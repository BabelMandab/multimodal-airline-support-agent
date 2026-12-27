from app.tools.registry import execute_tool, openai_tool_definitions
from app.agent.runtime import run_agent


def test_registry_blocks_unknown_tools():
    assert "error" in execute_tool("issue_refund", {})


def test_tool_schema_is_allowlisted_and_strict():
    definitions = openai_tool_definitions()
    names = {item["function"]["name"] for item in definitions}
    assert names == {"flight_status", "booking_lookup", "baggage_policy", "flight_search"}
    assert all(item["function"]["parameters"]["additionalProperties"] is False for item in definitions)


def test_demo_agent_uses_flight_status_tool(monkeypatch):
    from app.config import get_settings
    get_settings.cache_clear()
    monkeypatch.setenv("LLM_PROVIDER", "demo")
    get_settings.cache_clear()
    answer, calls, provider, model = run_agent("Check flight AI202 on 2026-12-24")
    assert provider == "demo"
    assert calls[0].name == "flight_status"
    assert "synthetic demo data" in answer.lower()
    get_settings.cache_clear()
