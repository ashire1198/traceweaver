# Demo microservice

This sample produces a checkout trace with an outgoing HTTP request to an inventory service. FastAPI and HTTPX are auto-instrumented and exported as OTLP/HTTP protobuf to the TraceWeaver API.

1. Start TraceWeaver with Docker Compose.
2. Create a project in the Trace Explorer and copy its UUID.
3. Add that UUID as `TRACEWEAVER_PROJECT_ID` in your local `.env` file.
4. Start the demo services with `docker compose --profile demo up --build`.
5. Call `curl http://localhost:8088/checkout` several times.
6. Refresh the Trace Explorer and select a trace.

The demo exporter points at the Compose-internal API hostname and attaches `X-Project-ID`. Do not use this unauthenticated development setup with production telemetry.
