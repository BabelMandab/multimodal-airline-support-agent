# Airline Support Agent

An airline customer-support assistant built with Python, FastAPI, and LLM tool calling. It has a responsive browser chat interface, bounded conversation context, browser voice input, and an image-attachment path for vision-capable models.

> **Demo boundary:** the airline adapter uses fictional records and read-only operations. It does not connect to a real airline, access real passenger records, or change/cancel/refund bookings. Do not enter real passenger information. A production integration requires authorised airline APIs, passenger authentication, and audit controls.

## Project progress

| Work area | Planned share | Status |
|---|---:|---|
| Agent foundation | **30%** | Complete |
| Customer experience | **30%** | Complete |
| Quality and deployment | **40%** | Next |

## Current features

- Flight status and flight search against a synthetic schedule.
- Fictional booking lookup and clearly labelled baggage examples.
- Explicit allow-list of read-only functions exposed to the LLM.
- Deterministic demo mode, no API key or model download required.
- Optional Ollama or OpenAI-compatible function calling.
- Responsive browser chat with quick prompts and visible tool-call traces.
- Bounded conversation context: up to 12 messages, 500 conversations, and one-hour inactivity expiry.
- Browser microphone input through the Web Speech API when supported by the browser.
- JPEG, PNG and WEBP image attachments up to 5 MB; checked and handled in memory.

## Architecture

\`\`\`mermaid
flowchart TD
  B[Customer browser] --> UI[Chat interface]
  UI --> API[FastAPI]
  UI --> VOICE[Browser speech recognition]
  API --> S[Bounded in-memory conversation store]
  API --> AG[Agent runtime]
  AG --> LLM[Ollama / OpenAI-compatible model]
  AG --> TOOLS[Allow-listed tools]
  TOOLS --> AD[Synthetic airline adapter]
  AD --> DATA[(Demo schedule and bookings)]
  AG --> OUT[Answer and tool trace]
  OUT --> UI
\`\`\`

## Run locally on macOS

Python 3.11 is recommended.

\`\`\`bash
git clone https://github.com/BabelMandab/multimodal-airline-support-agent.git
cd multimodal-airline-support-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
\`\`\`

Open <http://127.0.0.1:8000> for the chat interface and <http://127.0.0.1:8000/docs> for API documentation. The default \`LLM_PROVIDER=demo\` mode works without model downloads or an API key.

### Optional LLM tool calling

For Ollama, install and open Ollama, then pull a compatible text model:

\`\`\`bash
ollama pull llama3.2:3b
\`\`\`

Set \`LLM_PROVIDER=ollama\` and \`OLLAMA_MODEL=llama3.2:3b\` in \`.env\`. For image understanding, choose a vision-capable model supported by your local Ollama setup and use its model name instead. For OpenAI, set \`LLM_PROVIDER=openai\`, \`OPENAI_API_KEY\`, and \`OPENAI_MODEL\`. Keep secrets in \`.env\`; never commit them.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | \`/\` | Browser chat interface |
| GET | \`/health\` | Health and active conversation count |
| GET | \`/api/tools\` | List available functions |
| POST | \`/api/chat\` | Text chat with conversation context |
| POST | \`/api/chat/attachment\` | Chat with an image attachment |
| DELETE | \`/api/conversations/{conversation_id}\` | Clear conversation context |

## Tests

\`\`\`bash
pytest -q
\`\`\`

Tests cover airline tools, allow-list enforcement, conversation bounds, follow-up context, homepage delivery, and image-upload validation.

## Important limitations

- Conversation history is held in memory in a single server process. It disappears on restart and is not shared across multiple workers. Use Redis or a database-backed session store for deployment.
- Browser voice input depends on browser support for the Web Speech API; Chrome is recommended for the demo. Speech is converted to text in the browser, not uploaded as raw audio.
- Image understanding requires a vision-capable configured model. Demo mode accepts and validates attachments but explicitly does not interpret them.
- Images are size- and MIME-checked and are not persisted, but production use needs malware scanning, decoding/normalisation, request timeouts, and stronger content controls.
- Authentication, passenger identity verification, real airline integrations, write actions, and production-grade observability are not implemented.

## Engineering principles

1. Business functions live behind typed, testable tool contracts.
2. Only explicitly registered functions can be called by the LLM.
3. Synthetic results are labelled as examples, never presented as live flight data.
4. Core behaviour is testable without external model credentials.
5. Real passenger data, payments, and booking changes require separate authorisation, authentication, and auditing.

## License

MIT. This learning and portfolio prototype uses fictional airline names, records, flight numbers, and policies.
