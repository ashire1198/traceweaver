from fastapi.testclient import TestClient

from app.main import app
from app.routers.otlp import _attributes

client = TestClient(app)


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


def test_attribute_decoder_handles_common_otlp_types() -> None:
    from opentelemetry.proto.common.v1.common_pb2 import KeyValue

    entries = [
        KeyValue(key="service.name", value={"string_value": "checkout"}),
        KeyValue(key="retry", value={"int_value": 3}),
        KeyValue(key="sampled", value={"bool_value": True}),
    ]
    assert _attributes(entries) == {
        "service.name": "checkout",
        "retry": 3,
        "sampled": True,
    }
