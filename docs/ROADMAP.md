# Delivery Roadmap

## Day 1 — 30%: Agent foundation
- [x] Define product scope and safe demo boundary.
- [x] Build FastAPI service and typed request/response contracts.
- [x] Implement synthetic airline tools and strict tool registry.
- [x] Add deterministic demo execution and LLM function-calling path.
- [x] Add initial unit tests and macOS setup docs.
- [x] Push as `day-1: foundation + airline tool layer`.

## Day 2 — 30%: Customer experience + multimodality
- [ ] Build responsive customer chat UI and tool-trace display.
- [ ] Add conversation state and useful context handling.
- [ ] Add image attachment endpoint for demo travel-document/boarding-pass extraction with clear synthetic-only behaviour.
- [ ] Add browser microphone input and audio transcription path.
- [ ] Improve validation, file limits, and user-facing errors.
- [ ] Add tests for UI API contracts and multimodal failure cases.
- [ ] Push as `day-2: multimodal interface + conversations`.

## Day 3 — 40%: Quality + production-minded engineering
- [ ] Add an evaluation set for intent routing, tool choice, correctness, and abstention.
- [ ] Add prompt-injection, PII minimisation, and unsafe-action tests.
- [ ] Add structured logs, request IDs, and metrics.
- [ ] Add rate limiting and upload constraints.
- [ ] Add Dockerfile and Compose for local reproducibility.
- [ ] Add GitHub Actions for linting and tests.
- [ ] Finish architecture, threat model, runbook, and demo guide.
- [ ] Push as `day-3: evaluation + hardening + release`.

## Exit criteria
- A new developer can run the application from the README.
- Tests pass without external model credentials.
- LLM function calling is optional and isolated behind a provider boundary.
- Synthetic/demo data is clearly labelled at API and UI boundaries.
- Any real airline or passenger-data connection remains disabled until authorised credentials, data contracts, authentication, and audit controls exist.
