from fastapi import APIRouter, HTTPException, Request, Response
from google.protobuf.message import DecodeError
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import (
    ExportTraceServiceRequest,
)

router = APIRouter(prefix="/v1", tags=["otlp"])


@router.post("/traces")
async def ingest_traces(request: Request) -> Response:
    """Accept OTLP/HTTP protobuf trace export requests.

    Persistence and tenant authentication are intentionally the next milestone;
    this endpoint validates the wire format rather than silently accepting data.
    """
    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="Empty OTLP request body")

    payload = ExportTraceServiceRequest()
    try:
        payload.ParseFromString(body)
    except DecodeError as exc:
        raise HTTPException(
            status_code=400, detail="Invalid OTLP protobuf payload"
        ) from exc

    resource_spans = len(payload.resource_spans)
    span_count = sum(
        len(scope_spans.spans)
        for resource in payload.resource_spans
        for scope_spans in resource.scope_spans
    )
    # TODO: authenticate project, normalize/redact attributes, and persist spans.
    return Response(
        status_code=200,
        media_type="application/x-protobuf",
        content=b"",
        headers={
            "X-TraceWeaver-Resource-Spans": str(resource_spans),
            "X-TraceWeaver-Spans-Received": str(span_count),
        },
    )
