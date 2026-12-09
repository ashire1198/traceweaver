# Contributing

Thanks for helping build TraceWeaver.

## Local setup

1. Install Docker and Docker Compose.
2. Copy `.env.example` to `.env`.
3. Start the stack with `docker compose up --build`.
4. Open the API docs at `http://localhost:8000/docs`.

For backend-only work, use Python 3.12:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pip install pytest httpx ruff
pytest
ruff check app tests
```

## Engineering guidelines

- Keep ingestion, normalization, correlation, and analysis independently testable.
- Prefer typed domain models and explicit boundaries.
- Make processing idempotent; assume telemetry may be delivered more than once.
- Never log credentials or raw sensitive telemetry attributes.
- Distinguish measured facts from inferred hypotheses.
- Add tests for bug fixes and new behavior.

## Pull requests

Keep changes focused, describe the motivation and validation performed, and update docs when behavior or configuration changes.
