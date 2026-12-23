"""Strict allow-listed tool registry exposed to the LLM."""
from dataclasses import dataclass
from typing import Callable
from pydantic import ValidationError
from app.tools.airline import flight_status, booking_lookup, baggage_policy, flight_search


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict
    handler: Callable[[dict], dict]


TOOL_SPECS = [
    ToolSpec("flight_status", "Look up a flight's schedule and current demo status by flight number and date.",
             {"type": "object", "properties": {"flight_number": {"type": "string"}, "travel_date": {"type": "string", "description": "YYYY-MM-DD"}}, "required": ["flight_number", "travel_date"], "additionalProperties": False}, flight_status),
    ToolSpec("booking_lookup", "Read a synthetic demo booking using the booking reference and passenger surname.",
             {"type": "object", "properties": {"booking_reference": {"type": "string"}, "passenger_last_name": {"type": "string"}}, "required": ["booking_reference", "passenger_last_name"], "additionalProperties": False}, booking_lookup),
    ToolSpec("baggage_policy", "Return a synthetic baggage allowance example for cabin and route type.",
             {"type": "object", "properties": {"cabin": {"type": "string", "enum": ["economy", "premium_economy", "business", "first"]}, "route_type": {"type": "string", "enum": ["domestic", "international"]}}, "required": ["cabin", "route_type"], "additionalProperties": False}, baggage_policy),
    ToolSpec("flight_search", "Search the synthetic schedule by airport codes and travel date.",
             {"type": "object", "properties": {"origin": {"type": "string"}, "destination": {"type": "string"}, "travel_date": {"type": "string", "description": "YYYY-MM-DD"}}, "required": ["origin", "destination", "travel_date"], "additionalProperties": False}, flight_search),
]

TOOL_MAP = {tool.name: tool for tool in TOOL_SPECS}


def openai_tool_definitions() -> list[dict]:
    return [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.parameters}}
            for t in TOOL_SPECS]


def execute_tool(name: str, arguments: dict) -> dict:
    spec = TOOL_MAP.get(name)
    if spec is None:
        return {"error": f"Tool '{name}' is not allowed."}
    try:
        return spec.handler(arguments)
    except (ValidationError, ValueError) as exc:
        return {"error": "Invalid tool arguments", "details": str(exc)}
