# Tool Contracts — Agent Foundation (30%)

All tools are read-only and use synthetic data. The registry is the only path through which the LLM can invoke business functions.

| Tool | Required arguments | Behaviour |
|---|---|---|
| `flight_status` | `flight_number`, `travel_date` | Finds a matching row in a small deterministic demo schedule. |
| `booking_lookup` | `booking_reference`, `passenger_last_name` | Looks up a fictional booking fixture. |
| `baggage_policy` | `cabin`, `route_type` | Returns a clearly labelled baggage allowance example. |
| `flight_search` | `origin`, `destination`, `travel_date` | Filters the synthetic demo schedule. |

## Guardrails

- Tool names are explicitly allow-listed in `app/tools/registry.py`.
- JSON schemas reject unknown properties.
- Pydantic validates tool arguments at execution time.
- Unknown tools return an error object and are not executed.
- No tools exist for cancellation, refunds, rebooking, seat changes, check-in, payment or ticket issuance.
- A production booking lookup must authenticate the passenger; the demo surname check is not an identity-verification mechanism.
- Input pattern checks reject common prompt-extraction and unsupported-write requests before model invocation. These are heuristics, not a full prompt-injection defence.
- The tool allow-list remains the enforcement boundary for operations the model can invoke.
