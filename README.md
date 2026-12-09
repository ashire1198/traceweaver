# TraceWeaver

**An open-source distributed event intelligence platform** for reconstructing microservice execution flows, visualizing service dependencies, detecting anomalies, and investigating production incidents with evidence-grounded AI.

> Status: early development. The API accepts OTLP/HTTP protobuf traces and persists them in PostgreSQL. A React trace explorer and instrumented two-service demo are now included.

## MVP goals

- [x] Accept OpenTelemetry traces over OTLP/HTTP protobuf.
- [x] Persist traces and spans in PostgreSQL.
- [x] Create projects and query trace/span data.
- [x] Explore traces in a React waterfall view.
- [x] Run an instrumented checkout → inventory demo.
- [ ] Derive and visualize service-to-service dependencies.
- [ ] Keep observations, inferred hypotheses, and AI-generated explanations distinct.

## Architecture

TraceWeaver starts as a modular monolith with independently scalable background workers.

| Area | Technology |
|---|---|
| Web application | React, TypeScript, Tailwind CSS |
| API | Python, FastAPI |
| Persistence | PostgreSQL |
| Async processing | Redis (worker pipeline planned) |
| Trace ingestion | OpenTelemetry OTLP/HTTP protobuf |
| Local development | Docker Compose |

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

Open the Trace Explorer at [http://localhost:3000](http://localhost:3000) and API docs at [http://localhost:8000/docs](http://localhost:8000/docs).

Create a project in the UI. Copy the generated project UUID, then add it to `.env`:

```dotenv
TRACEWEAVER_PROJECT_ID=<your-project-uuid>
```

Start the sample services:

```bash
docker compose --profile demo up --build
```

Generate a distributed trace:

```bash
curl http://localhost:8088/checkout
```

Refresh the Trace Explorer. The trace should contain checkout and inventory service spans. The sample services use OpenTelemetry auto-instrumentation and export OTLP/HTTP protobuf to the API.

If the project ID changes, update `.env` and recreate the demo service:

```bash
docker compose --profile demo up -d --force-recreate demo-checkout
```

## Manual project and trace APIs

Create a project:

```bash
curl -X POST http://localhost:8000/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name":"local-demo"}'
```

Use the returned project `id` as `X-Project-ID` for trace ingestion and queries. This project ID is a routing identifier, **not an authentication credential**; authentication and API keys are not implemented yet.

Query traces and spans:

```bash
curl http://localhost:8000/v1/traces -H "X-Project-ID: <project-id>"
curl http://localhost:8000/v1/traces/<trace-id>/spans -H "X-Project-ID: <project-id>"
```

## Development

Frontend standalone development:

```bash
cd frontend
npm install
npm run dev
```

Backend tests and lint:

```bash
cd backend
pip install -r requirements-dev.txt
alembic upgrade head
ruff check app tests migrations
pytest
```

## Repository layout

```
frontend/          React Trace Explorer
backend/           FastAPI API, domain modules, and migrations
examples/          Instrumented checkout and inventory demo services
workers/           Asynchronous processing workers (planned)
infrastructure/    Deployment configuration (planned)
sdk/               Client helpers (planned)
docs/              Architecture and development docs
scripts/           Developer utilities
.github/           CI workflows and issue templates
```

## Development principles

1. **Evidence before explanation:** every incident claim should link to the telemetry that supports it.
2. **Deterministic core:** correlation, graph construction, and anomaly signals must be reproducible without an LLM.
3. **Tenant isolation:** telemetry is scoped to a project. Authentication and organization membership are not implemented yet.
4. **Safe telemetry:** sensitive-attribute redaction is not implemented yet; avoid sending production secrets or personal data.
5. **Provider independence:** AI providers are adapters, never dependencies of core analysis.

## Roadmap

- [x] Repository and project direction
- [x] Database configuration and initial migrations
- [x] OTLP ingestion and trace/span persistence
- [x] Trace waterfall UI and sample instrumented services
- [ ] Service dependency graph
- [ ] Incident reconstruction and event timeline
- [ ] Deterministic anomaly detection
- [ ] Evidence-grounded AI investigation
- [ ] Authentication, telemetry redaction, security hardening, docs, and release

## Contributing

Contributions and design discussions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow. Security issues should be reported privately; see [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
