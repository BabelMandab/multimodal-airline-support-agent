# Airline Support Agent

An airline customer-support assistant built with Python, FastAPI, and LLM tool calling. It includes a responsive browser chat interface, bounded conversation context, browser voice input, and an image-attachment path for vision-capable models.

> **Demo boundary:** the airline adapter uses fictional records and read-only operations. It does not connect to a real airline, access real passenger records, or change/cancel/refund bookings. Do not enter real passenger information. A production integration requires authorised airline APIs, passenger authentication, and audit controls.

## Project progress

| Work area | Planned share | Status |
|---|---:|---|
| Agent foundation | **30%** | Complete |
| Customer experience | **30%** | Complete |
| Quality and deployment | **40%** | Complete |

## Features

- Flight status and flight search against a synthetic schedule.
- Fictional booking lookup and clearly labelled baggage examples.
- Explicit allow-list of read-only functions exposed to the LLM.
- Deterministic demo mode, no API key or model download required.
- Optional Ollama or OpenAI-compatible function calling.
- Responsive browser chat with quick prompts and visible tool-call traces.
- Bounded conversation context: up to 12 messages, 500 conversations, and one-hour inactivity expiry.
- Browser microphone input through the Web Speech API when supported by the browser.
- JPEG, PNG and WEBP image attachments up to 5 MB; checked and handled in memory.
- Input guards for common prompt-extraction attempts and unsupported booking write actions.
- Request IDs, JSON-formatted request logs, per-process request metrics and per-IP rate limiting.
- Deterministic evaluation cases for tool selection, expected answer content, missing information and safety refusals.
- Docker image, Compose file and GitHub Actions checks.

## Architecture

```mermaid
flowchart TD
  B[Customer browser] --> UI[Chat interface]
  UI --> API[FastAPI]
  UI --> VOICE[Browser speech recognition]
  API --> MW[Request ID, size and rate controls]
  MW --> S[Bounded conversation store]
  MW --> AG[Agent runtime]
  AG --> SAFE[Input safety checks]
  SAFE --> LLM[Ollama / OpenAI-compatible model]
  SAFE --> TOOLS[Allow-listed tools]
  TOOLS --> AD[Synthetic airline adapter]
  AD --> DATA[(Demo schedule and bookings)]
  API --> OBS[Request metrics and JSON logs]
  AG --> OUT[Answer and tool trace]
  OUT --> UI
```

## Run locally on macOS

Python 3.11 is recommended.

```bash
git clone https://github.com/BabelMandab/multimodal-airline-support-agent.git
cd multimodal-airline-support-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000> for the chat interface, <http://127.0.0.1:8000/docs> for API documentation, <http://127.0.0.1:8000/health> for health status and <http://127.0.0.1:8000/metrics> for in-memory request metrics.

The default `LLM_PROVIDER=demo` mode works without model downloads or an API key.

### Optional LLM tool calling

For Ollama, install and open Ollama, then pull a compatible text model:

```bash
ollama pull llama3.2:3b
```

Set `LLM_PROVIDER=ollama` and `OLLAMA_MODEL=llama3.2:3b` in `.env`. For image understanding, choose a vision-capable model supported by your local Ollama setup. For OpenAI, set `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, and `OPENAI_MODEL`. Keep secrets in `.env`; never commit them.

## Tests and evaluation

```bash
python -m pytest -q
python -m compileall -q app evaluation
python -m evaluation.run_evaluation
```

The evaluation is a deterministic smoke/evaluation set for the demo router. It checks expected tool selection and key answer phrases across supported and refused requests. It is **not** a statistically meaningful LLM benchmark, model-quality score, or security certification. Extend `evaluation/cases.json` with reviewed examples as the application grows.

## Run with Docker

```bash
docker compose up --build
```

The container uses demo mode by default. To connect to Ollama running on your Mac, set `OLLAMA_BASE_URL=http://host.docker.internal:11434/v1` and `LLM_PROVIDER=ollama` in your shell or `.env` before starting Compose. Use a vision-capable model if you want image analysis.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Browser chat interface |
| GET | `/health` | Health and active conversation count |
| GET | `/metrics` | In-memory request counters and average latency |
| GET | `/api/tools` | List available functions |
| POST | `/api/chat` | Text chat with conversation context |
| POST | `/api/chat/attachment` | Chat with an image attachment |
| DELETE | `/api/conversations/{conversation_id}` | Clear conversation context |

API requests return an `X-Request-ID` header. API requests are rate-limited per client IP; the default is 60 requests per 60-second window. Request logs intentionally exclude prompt text, uploaded content, booking references and other user-provided data.

## Important limitations

- Conversation history, rate-limit counters and metrics are in memory in a single server process. They reset on restart and are not shared across multiple workers.
- The fixed-window rate limiter is not distributed and is not a substitute for an API gateway/WAF.
- Browser voice input depends on Web Speech API support; Chrome is recommended. Speech is transcribed in the browser, not uploaded as raw audio.
- Image understanding requires a vision-capable configured model. Demo mode validates attachments but explicitly does not interpret them.
- Uploads are size/MIME/signature checked and not persisted, but production use needs malware scanning, safe decoding, request timeouts and content controls.
- Safety checks are heuristic. The tool allow-list is the stronger enforcement boundary; neither is a substitute for server-side identity and authorisation.
- Authentication, passenger identity verification, real airline integrations, write actions and production-grade observability are not implemented.

See [Architecture](docs/ARCHITECTURE.md), [Threat Model](docs/THREAT_MODEL.md) and [Runbook](docs/RUNBOOK.md) before making deployment decisions.

## Engineering principles

1. Business functions live behind typed, testable tool contracts.
2. Only explicitly registered functions can be called by the LLM.
3. Synthetic results are labelled as examples, never presented as live flight data.
4. Core behaviour is testable without external model credentials.
5. Real passenger data, payments and booking changes require separate authorisation, authentication and auditing.

## License

MIT. This learning and portfolio prototype uses fictional airline names, records, flight numbers and policies.
