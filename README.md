# Multimodal Airline Support Agent

An airline customer-support assistant built with Python, FastAPI, and LLM tool calling. The application can answer questions about flights, bookings, baggage, and routes through a small set of explicit tools.

This repository is being developed in three practical work stages. The percentage split describes the planned project scope, not elapsed calendar time.

> **Demo boundary:** the current airline adapter uses fictional records and read-only operations. It does not connect to an airline, access real passenger records, or change/cancel/refund bookings. Do not enter real passenger information. A production integration requires authorised airline APIs, passenger authentication, and audit controls.

## Project progress

| Work stage | Planned share | What it covers | Status |
|---|---:|---|---|
| Agent foundation | **30%** | FastAPI backend, tool registry, synthetic airline adapter, LLM function calling, API contracts, tests | Complete |
| Customer experience | **30%** | Web chat interface, conversation context, voice input, image attachments, user-friendly error handling | In progress |
| Quality and deployment | **40%** | Evaluation, safety checks, logging, rate limits, Docker, CI, documentation, release checks | Planned |

## What it can do now

- Look up a flight's status in a synthetic schedule.
- Look up a fictional booking using its reference and passenger surname.
- Return clearly labelled baggage-policy examples.
- Search the synthetic schedule by origin, destination, and date.
- Run in deterministic demo mode without an API key.
- Optionally use Ollama or OpenAI-compatible chat completions for function calling.
- Restrict tool execution to an explicit allow-list of read-only functions.

## Architecture

```mermaid
flowchart TD
  C[Customer] --> API[FastAPI chat API]
  API --> AG[Agent runtime]
  AG --> LLM[Ollama / OpenAI tool calling]
  AG --> REG[Allow-listed tool registry]
  REG --> AD[Airline adapter]
  AD --> DATA[(Synthetic schedule + bookings)]
  REG --> RESULT[Validated tool result]
  RESULT --> AG
  AG --> RESP[Answer + tool trace]
  RESP --> C
```

The airline adapter is currently an in-memory synthetic fixture. It is separated from the agent so an approved airline integration can be added later without letting the language model call arbitrary business functions.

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
```

### Start in demo mode

The default setting is `LLM_PROVIDER=demo`. No model download or API key is needed.

```bash
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive API explorer and <http://127.0.0.1:8000/health> for the health check.

Try this request under `POST /api/chat`:

```json
{
  "message": "Check flight AI202 on 2026-12-24"
}
```

Other demo prompts:

- `Look up booking A1B2C3, surname Sharma`
- `What is the economy domestic baggage allowance?`
- `Check AI503 on 2026-12-24`

The fixture data and dates are fictional and fixed so that tests remain repeatable.

### Use Ollama for LLM tool calling

Install and open Ollama, then download a compatible model:

```bash
ollama pull llama3.2:3b
```

Set these values in `.env`:

```ini
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2:3b
```

Restart the API. The model can select from the registered tools; the allow-list remains enforced.

### Use OpenAI

Set `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, and optionally `OPENAI_MODEL` in `.env`. Never commit `.env` or API keys.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service health and active provider |
| GET | `/api/tools` | List available tool names and descriptions |
| POST | `/api/chat` | Run the agent and return its answer and tool trace |

## Tests

```bash
pytest -q
```

The initial tests cover synthetic airline tools, argument validation, allow-listed functions, and deterministic demo routing.

## Engineering principles

1. Business functions live behind typed, testable tool contracts.
2. Only explicitly registered tools can be called by the LLM.
3. Synthetic results are labelled as examples, never presented as live flight data.
4. Core behaviour is testable without external model credentials.
5. Real passenger data, payments, and booking changes require separate authorisation, authentication, and auditing.

## License

MIT. This is a learning and portfolio prototype; airline names, records, flight numbers, and policies in the fixtures are fictional examples.
