# Project Progress

## Agent foundation — 30% (complete)
- [x] Define product scope and demo boundaries.
- [x] Build FastAPI service and typed request/response contracts.
- [x] Implement synthetic airline tools and strict tool registry.
- [x] Add deterministic demo execution and LLM function-calling path.
- [x] Add unit tests and macOS setup instructions.
- [x] Publish the working backend and tool layer.

## Customer experience — 30% (complete)
- [x] Build a responsive customer chat interface and tool-call trace.
- [x] Add bounded conversation context and a clear-conversation action.
- [x] Add image attachment support with MIME, signature and size checks.
- [x] Add browser microphone input using the Web Speech API where available.
- [x] Improve validation, error messages and mobile layout.
- [x] Add tests for conversation continuity and attachment validation.
- [x] Publish the customer-facing application.

## Quality and deployment — 40% (next)
- [ ] Add an evaluation set for intent routing, tool selection, answer correctness and abstention.
- [ ] Add prompt-injection, PII-minimisation and unsafe-action tests.
- [ ] Add structured logs, request IDs and metrics.
- [ ] Add rate limits and upload constraints.
- [ ] Add Dockerfile and Compose for reproducible local setup.
- [ ] Add GitHub Actions for linting and tests.
- [ ] Finish the architecture guide, threat model, runbook and demo instructions.
- [ ] Publish the hardened application.

## Completion criteria
- A new developer can run the app by following the README.
- Tests pass without external model credentials.
- LLM function calling is optional and isolated behind a provider boundary.
- Synthetic data is clearly labelled in API responses and the interface.
- Real airline or passenger-data access stays disabled until authorised credentials, data contracts, authentication and audit controls are in place.

## Commit style
Use short, specific messages that describe the code change, such as:
- \`Add flight status and booking lookup tools\`
- \`Build the customer chat interface\`
- \`Add evaluation tests and Docker setup\`

Avoid calendar-day labels and generic project-management wording.
