from fastapi.testclient import TestClient
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
from opentelemetry.proto.common.v1.common_pb2 import AnyValue, KeyValue

from app.main import app
from app.routers.otlp import _attributes

client = TestClient(app)


def _sample_payload() -> bytes:
    request = ExportTraceServiceRequest()
    resource_spans = request.resource_spans.add()
    resource_spans.resource.attributes.append(
        KeyValue(key="service.name", value=AnyValue(string_value="checkout"))
    )
    scope_spans = resource_spans.scope_spans.add()
    span = scope_spans.spans.add()
    span.trace_id = bytes.fromhex("0123456789abcdef0123456789abcdef")
    span.span_id = bytes.fromhex("0123456789abcdef")
    span.name = "GET /checkout"
    span.start_time_unix_nano = 1_700_000_000_000_000_000
    span.end_time_unix_nano = 1_700_000_000_125_000_000
    span.status.code = 2
    span.attributes.append(KeyValue(key="http.method", value=AnyValue(string_value="GET")))
    return request.SerializeToString()


def test_otlp_requires_project_header() -> None:
    response = client.post("/v1/traces", content=b"not-protobuf")
    assert response.status_code == 400
    assert response.json()["detail"] == "X-Project-ID header is required"


def test_otlp_rejects_invalid_project_header() -> None:
    response = client.post(
        "/v1/traces",
        headers={"X-Project-ID": "not-a-uuid"},
        content=b"not-protobuf",
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "X-Project-ID must be a UUID"


def test_project_ingestion_is_idempotent_and_queryable() -> None:
    project_response = client.post("/v1/projects", json={"name": "integration-test"})
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]
    headers = {"X-Project-ID": project_id, "Content-Type": "application/x-protobuf"}
    payload = _sample_payload()

    first_ingest = client.post("/v1/traces", content=payload, headers=headers)
    assert first_ingest.status_code == 200
    assert first_ingest.headers["X-TraceWeaver-Spans-Received"] == "1"

    second_ingest = client.post("/v1/traces", content=payload, headers=headers)
    assert second_ingest.status_code == 200

    traces_response = client.get("/v1/traces", headers=headers)
    assert traces_response.status_code == 200
    traces = traces_response.json()["items"]
    assert len(traces) == 1
    assert traces[0]["span_count"] == 1
    assert traces[0]["error_count"] == 1
    assert traces[0]["service_names"] == ["checkout"]

    spans_response = client.get(
        "/v1/traces/0123456789abcdef0123456789abcdef/spans",
        headers=headers,
    )
    assert spans_response.status_code == 200
    spans = spans_response.json()["spans"]
    assert len(spans) == 1
    assert spans[0]["name"] == "GET /checkout"
    assert spans[0]["duration_ms"] == 125.0


def test_attribute_decoder_handles_common_otlp_types() -> None:
    entries = [
        KeyValue(key="service.name", value=AnyValue(string_value="checkout")),
        KeyValue(key="retry", value=AnyValue(int_value=3)),
        KeyValue(key="sampled", value=AnyValue(bool_value=True)),
    ]
    assert _attributes(entries) == {
        "service.name": "checkout",
        "retry": 3,
        "sampled": True,
    }
