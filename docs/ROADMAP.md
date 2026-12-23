# Project Progress

## Agent foundation — 30% (complete)
- [x] Define the product scope and demo boundaries.
- [x] Build the FastAPI service and typed request/response contracts.
- [x] Implement synthetic airline tools and the strict tool registry.
- [x] Add deterministic demo execution and the LLM function-calling path.
- [x] Add initial unit tests and macOS setup instructions.
- [x] Publish the working backend and tool layer.

## Customer experience — 30% (next)
- [ ] Build a responsive customer chat interface and tool-call trace.
- [ ] Add conversation state and context handling.
- [ ] Add an image attachment flow for synthetic travel-document examples.
- [ ] Add browser microphone input and an audio transcription path.
- [ ] Improve validation, upload limits, and user-facing errors.
- [ ] Add tests for the interface and multimodal failure cases.
- [ ] Publish the customer-facing application.

## Quality and deployment — 40%
- [ ] Add an evaluation set for intent routing, tool selection, answer correctness, and abstention.
- [ ] Add prompt-injection, PII-minimisation, and unsafe-action tests.
- [ ] Add structured logs, request IDs, and metrics.
- [ ] Add rate limits and upload constraints.
- [ ] Add Dockerfile and Compose for reproducible local setup.
- [ ] Add GitHub Actions for linting and tests.
- [ ] Finish the architecture guide, threat model, runbook, and demo instructions.
- [ ] Publish the hardened application.

## Completion criteria
- A new developer can run the app by following the README.
- Tests pass without external model credentials.
- LLM function calling is optional and isolated behind a provider boundary.
- Synthetic data is clearly labelled in API responses and the interface.
- Real airline or passenger-data access stays disabled until authorised credentials, data contracts, authentication, and audit controls are in place.

## Commit style
Use short, descriptive messages that say what changed, for example:
- `Add flight status and booking lookup tools`
- `Build the customer chat interface`
- `Add evaluation tests and Docker setup`

Avoid calendar-day labels and generic project-management wording in commit messages.
