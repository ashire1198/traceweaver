# TraceWeaver

**An open-source distributed event intelligence platform** for reconstructing microservice execution flows, visualizing service dependencies, detecting anomalies, and investigating production incidents with evidence-grounded AI.

> Status: early development. The initial milestone is a locally runnable trace-ingestion and exploration MVP.

## MVP goals

- Accept OpenTelemetry traces over OTLP/HTTP.
- Persist traces and spans in PostgreSQL.
- Explore traces as an interactive waterfall.
- Derive and visualize service-to-service dependencies.
- Keep observations, inferred hypotheses, and AI-generated explanations distinct.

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

## Repository layout

```
frontend/          React application
backend/           FastAPI API and domain modules
workers/           Asynchronous processing workers
infrastructure/    Docker and deployment configuration
sdk/               Client helpers (planned)
examples/          Sample instrumented services (planned)
docs/              Architecture and development docs
scripts/           Developer utilities
.github/           CI workflows and issue templates
```

## Quick start

The initial scaffold is being built out. Once the MVP services are in place:

```bash
cp .env.example .env
docker compose up --build
```

The API health endpoint will be available at `http://localhost:8000/health`.

## Development principles

1. **Evidence before explanation:** every incident claim should link to the telemetry that supports it.
2. **Deterministic core:** correlation, graph construction, and anomaly signals must be reproducible without an LLM.
3. **Tenant isolation:** all persisted project data is scoped to an organization/project.
4. **Safe telemetry:** redact configured sensitive attributes before persistence.
5. **Provider independence:** AI providers are adapters, never dependencies of core analysis.

## Roadmap

- [x] Repository and project direction
- [ ] Foundation, configuration, health checks, and database migrations
- [ ] OTLP ingestion and trace/span persistence
- [ ] Trace waterfall UI
- [ ] Service dependency graph
- [ ] Incident reconstruction and event timeline
- [ ] Deterministic anomaly detection
- [ ] Evidence-grounded AI investigation
- [ ] Security hardening, tests, docs, and release

## Contributing

Contributions and design discussions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow. Security issues should be reported privately; see [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
