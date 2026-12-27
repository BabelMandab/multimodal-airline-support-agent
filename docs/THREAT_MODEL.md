# Threat Model and Security Notes

## Scope

This is a portfolio prototype, not a production airline system. It does not connect to reservation systems, accept payments, perform booking mutations, or authenticate real passengers.

## Assets

- Model-provider credentials in the local `.env` file.
- User text and uploaded image bytes held transiently in process memory.
- Synthetic conversation state and demo fixture data.
- Application availability and integrity of read-only tool outputs.

## Threats and current controls

| Threat | Current control | Remaining limitation |
|---|---|---|
| LLM attempts unapproved action | Tool allow-list exposes read-only functions only; deterministic guard rejects common cancel/refund/rebook requests | Pattern checks are not a complete policy engine; production tools need server-side authorisation and confirmation |
| Prompt injection / prompt extraction | System instruction plus deterministic checks for common override and prompt-extraction phrases | Heuristic detection can miss novel phrasing; never rely on it as the only security boundary |
| Malformed tool arguments | Strict JSON schemas and Pydantic validation | Add property-based and fuzz tests before production |
| Oversized uploads | 5 MB read limit, image MIME allow-list and file-signature checks | Reverse-proxy body limits, image decoder hardening, malware scanning and content disarm are still needed |
| Request floods | Per-IP fixed-window limit in one process | Not distributed; behind a reverse proxy, trust client IP only from known proxy headers |
| Sensitive content in logs | Logs include request ID, path, status and timing only; request bodies and prompts are not logged | Provider processing still handles the prompt; formal retention and privacy controls are needed |
| Data exposure across customers | Demo data only; conversation IDs are unguessable UUIDs | No authentication/ownership check; never use with real passenger data |
| Provider credential leakage | `.env` ignored by Git; CI uses no API credential | Secret manager and rotation are needed for deployment |

## Required before any real deployment

1. Integrate airline APIs only under written authorisation and documented data contracts.
2. Authenticate customers and enforce booking ownership at the API boundary.
3. Add role-based access, audit events, retention/deletion policy and encryption.
4. Replace in-memory sessions/rate limiting with shared infrastructure.
5. Place the service behind TLS, a trusted reverse proxy and WAF/API gateway.
6. Scan and decode uploaded images in a sandbox; define privacy and retention requirements.
7. Run a formal security review, penetration test and model red-team exercise.
8. Add human approval and idempotency controls for any future write actions.
