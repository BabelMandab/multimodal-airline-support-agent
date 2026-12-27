# Local Runbook

## Start the service

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open the UI at `http://127.0.0.1:8000`, API docs at `/docs`, health at `/health`, and process metrics at `/metrics`.

## Run checks

```bash
python -m pytest -q
python -m compileall -q app evaluation
python evaluation/run_evaluation.py
```

## Container

```bash
docker compose up --build
```

The container defaults to demo mode. To use Ollama from Docker Desktop on macOS, set `OLLAMA_BASE_URL=http://host.docker.internal:11434/v1` in the environment and select a model available in Ollama. Image understanding needs a vision-capable model.

## Diagnose common issues

- **Port 8000 is busy:** start on another port with `uvicorn app.main:app --reload --port 8001`.
- **Ollama connection refused:** confirm Ollama is running and the base URL is reachable from the app runtime.
- **Model has no vision support:** image upload may succeed, but the provider may reject image content. Select a vision-capable model or use text-only mode.
- **Rate limit reached:** wait until the fixed window expires; adjust `RATE_LIMIT_REQUESTS` for local experiments.
- **Metrics reset:** request counters are in memory and reset whenever the app restarts.

## Operational notes

- Never commit `.env` or API keys.
- This sample uses synthetic fixtures only.
- The rate limiter, sessions and metrics are per-process; do not run multiple workers and assume global limits.
- Do not expose this local demo directly to the public internet.
