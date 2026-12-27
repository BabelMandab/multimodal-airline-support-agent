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
- [x] Improve validation, user-facing errors and mobile layout.
- [x] Add tests for conversation continuity and attachment validation.
- [x] Publish the customer-facing application.

## Quality and deployment — 40% (complete)
- [x] Add a deterministic evaluation set for intent routing, tool selection, answer content and abstention.
- [x] Add prompt-extraction and unsupported write-action guards with tests.
- [x] Add request IDs, JSON-formatted request logs, metrics and rate limiting.
- [x] Enforce request body and image upload limits.
- [x] Add Dockerfile and Compose for reproducible local setup.
- [x] Add GitHub Actions for compilation, tests, evaluation and container build.
- [x] Document architecture, trust boundaries, operational limitations and runbook.
- [x] Publish the completed application.

## Completion criteria
- A new developer can run the app locally or with Docker using the README.
- Tests and deterministic evaluation run without external model credentials.
- LLM function calling is optional and isolated behind a provider boundary.
- Synthetic data is clearly labelled in API responses and the interface.
- Logs and metrics avoid request bodies and prompts.
- Real airline or passenger-data access stays disabled until authorised credentials, data contracts, authentication and audit controls are in place.
