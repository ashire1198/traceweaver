# TraceWeaver

**An open-source distributed event intelligence platform** for reconstructing microservice execution flows, visualizing service dependencies, detecting anomalies, and investigating production incidents with evidence-grounded AI.

> Status: early development. The backend now supports project creation, OTLP trace ingestion, and persisted trace/span queries.

## MVP goals

- [x] Accept OpenTelemetry traces over OTLP/HTTP protobuf.
- [x] Persist traces and spans in PostgreSQL.
- [ ] Explore traces as an interactive waterfall.
- [ ] Derive and visualize service-to-service dependencies.
- [ ] Keep observations, inferred hypotheses, and AI-generated explanations distinct.

## Architecture

TraceWeaver starts as a modular monolith with independently scalable background workers.

| Area | Technology |
|---|---|
| Web application | React, TypeScript, Tailwind CSS |
| API | Python, FastAPI |
| Persistence | PostgreSQL (TimescaleDB-compatible design) |
| Async processing | Redis Streams / workers |
| Trace ingestion | OpenTelemetry OTLP |
| Graph visualization | React Flow |
| Charts | Apache ECharts |
| Search (planned) | OpenSearch |
| Local development | Docker Compose |

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

The API docs are at `http://localhost:8000/docs` and the health endpoint is at `http://localhost:8000/health`. The API container applies Alembic migrations before starting.

## Create a project

```bash
curl -X POST http://localhost:8000/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name":"local-demo"}'
```

Use the returned project `id` as `X-Project-ID` for trace ingestion and queries. This project ID is a routing identifier, **not an authentication credential**; authentication and API keys are still planned.

## Send traces

Configure an OpenTelemetry Collector or SDK exporter to send OTLP/HTTP protobuf to:

`http://localhost:8000/v1/traces`

Include the header `X-Project-ID: <project-id>`. The receiver currently accepts protobuf payloads up to 10 MiB per request.

## Query stored traces

```bash
curl http://localhost:8000/v1/traces \
  -H "X-Project-ID: <project-id>"

curl http://localhost:8000/v1/traces/<trace-id>/spans \
  -H "X-Project-ID: <project-id>"
```

## Repository layout

```
frontend/          React application
backend/           FastAPI API, domain modules, and migrations
workers/           Asynchronous processing workers
infrastructure/    Docker and deployment configuration
sdk/               Client helpers (planned)
examples/          Sample instrumented services (planned)
docs/              Architecture and development docs
scripts/           Developer utilities
.github/           CI workflows and issue templates
```

## Development principles

1. **Evidence before explanation:** every incident claim should link to the telemetry that supports it.
2. **Deterministic core:** correlation, graph construction, and anomaly signals must be reproducible without an LLM.
3. **Tenant isolation:** persisted telemetry is scoped to a project. Authentication and organization membership are not implemented yet.
4. **Safe telemetry:** sensitive-attribute redaction is not implemented yet; avoid sending production secrets or personal data.
5. **Provider independence:** AI providers are adapters, never dependencies of core analysis.

## Roadmap

- [x] Repository and project direction
- [x] Database configuration and initial migrations
- [x] OTLP ingestion and trace/span persistence
- [ ] Trace waterfall UI
- [ ] Service dependency graph
- [ ] Incident reconstruction and event timeline
- [ ] Deterministic anomaly detection
- [ ] Evidence-grounded AI investigation
- [ ] Authentication, telemetry redaction, security hardening, docs, and release

## Contributing

Contributions and design discussions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow. Security issues should be reported privately; see [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
