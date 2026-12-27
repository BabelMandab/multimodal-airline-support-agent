# Architecture Notes

## Request path

1. The browser submits text or a multipart request containing an image.
2. FastAPI validates the request and enforces body-size and per-client request limits.
3. A generated request ID is attached to the response and structured server log.
4. A bounded in-memory conversation store returns recent context (maximum 12 messages).
5. The agent applies deterministic input guards before model invocation.
6. In demo mode, a deterministic router calls only registered synthetic read-only tools. In model mode, the LLM may choose among the same allow-listed tool schemas.
7. Tool arguments are validated with Pydantic models. Unknown tools are rejected.
8. The answer and tool trace are returned to the browser. Metrics contain counts and timing, not prompt text.

## Main modules

- `app/main.py`: HTTP routes, request middleware, upload validation and service wiring.
- `app/agent/runtime.py`: deterministic demo router and provider-specific tool-calling loop.
- `app/tools/registry.py`: tool schemas, allow-list and validated dispatch.
- `app/tools/airline.py`: synthetic airline data adapter.
- `app/conversations.py`: bounded, expiring, single-process conversation storage.
- `app/security.py`: input checks for prompt-extraction attempts and unsupported write actions.
- `app/rate_limit.py`: fixed-window per-IP limiter.
- `app/observability.py`: in-memory request counters and latency aggregates.

## State and deployment model

The application currently targets a single-process local demo. Conversation state, rate-limit counters and metrics are in memory. Restarting the process clears all three. Running multiple workers or containers creates independent stores and can make limits inconsistent. Use Redis for shared session/rate-limit state and a central metrics/logging backend before scaling.

## Trust boundaries

- Browser text and image uploads are untrusted.
- Model-visible conversation history is user-controlled content.
- The LLM is not trusted to enforce permissions.
- The tool registry is the enforcement point: only the four read-only functions are callable.
- Synthetic fixture data is not a source of current airline truth.
- Model-provider APIs receive user prompts and images when configured; do not submit sensitive data without an approved privacy review.
