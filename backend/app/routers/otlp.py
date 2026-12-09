import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from google.protobuf.message import DecodeError
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
from sqlalchemy import Integer, cast, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Project, Span, Trace

router = APIRouter(prefix="/v1", tags=["otlp"])
MAX_OTLP_BODY_BYTES = 10 * 1024 * 1024


def _any_value(value):
    kind = value.WhichOneof("value")
    if kind == "string_value":
        return value.string_value
    if kind == "bool_value":
        return value.bool_value
    if kind == "int_value":
        return value.int_value
    if kind == "double_value":
        return value.double_value
    if kind == "bytes_value":
        return value.bytes_value.hex()
    if kind == "array_value":
        return [_any_value(item) for item in value.array_value.values]
    if kind == "kvlist_value":
        return {item.key: _any_value(item.value) for item in value.kvlist_value.values}
    return None


def _attributes(items) -> dict:
    return {item.key: _any_value(item.value) for item in items}


@router.post("/traces")
async def ingest_traces(request: Request, db: Session = Depends(get_db)) -> Response:
    """Ingest OTLP/HTTP protobuf traces into the project named by X-Project-ID."""
    raw_project_id = request.headers.get("X-Project-ID")
    if not raw_project_id:
        raise HTTPException(status_code=400, detail="X-Project-ID header is required")
    try:
        project_id = uuid.UUID(raw_project_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="X-Project-ID must be a UUID") from exc
    if db.get(Project, project_id) is None:
        raise HTTPException(status_code=404, detail="Project not found")

    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="Empty OTLP request body")
    if len(body) > MAX_OTLP_BODY_BYTES:
        raise HTTPException(status_code=413, detail="OTLP request exceeds 10 MiB limit")

    payload = ExportTraceServiceRequest()
    try:
        payload.ParseFromString(body)
    except DecodeError as exc:
        raise HTTPException(status_code=400, detail="Invalid OTLP protobuf payload") from exc

    touched: set[str] = set()
    received_count = 0
    for resource_group in payload.resource_spans:
        resource_attrs = _attributes(resource_group.resource.attributes)
        service_name = str(resource_attrs.get("service.name") or "unknown")[:255]
        for scope_group in resource_group.scope_spans:
            for otel_span in scope_group.spans:
                trace_id = otel_span.trace_id.hex()
                span_id = otel_span.span_id.hex()
                if not any(otel_span.trace_id) or not any(otel_span.span_id):
                    continue
                start = datetime.fromtimestamp(otel_span.start_time_unix_nano / 1_000_000_000, UTC)
                end = datetime.fromtimestamp(otel_span.end_time_unix_nano / 1_000_000_000, UTC)
                if end < start:
                    continue

                trace_stmt = insert(Trace).values(
                    project_id=project_id, trace_id=trace_id, start_time=start, end_time=end,
                    span_count=0, error_count=0, service_names=[],
                )
                db.execute(
                    trace_stmt.on_conflict_do_update(
                        index_elements=[Trace.project_id, Trace.trace_id],
                        set_={
                            "start_time": func.least(Trace.start_time, trace_stmt.excluded.start_time),
                            "end_time": func.greatest(Trace.end_time, trace_stmt.excluded.end_time),
                        },
                    )
                )
                span_values = {
                    "project_id": project_id,
                    "trace_id": trace_id,
                    "span_id": span_id,
                    "parent_span_id": otel_span.parent_span_id.hex() if any(otel_span.parent_span_id) else None,
                    "service_name": service_name,
                    "name": otel_span.name[:1024] or "(unnamed)",
                    "kind": int(otel_span.kind),
                    "start_time": start,
                    "end_time": end,
                    "duration_ms": (end - start).total_seconds() * 1000,
                    "status_code": int(otel_span.status.code),
                    "attributes": _attributes(otel_span.attributes),
                    "resource_attributes": resource_attrs,
                }
                span_stmt = insert(Span).values(**span_values)
                db.execute(
                    span_stmt.on_conflict_do_update(
                        index_elements=[Span.project_id, Span.trace_id, Span.span_id],
                        set_={
                            key: getattr(span_stmt.excluded, key)
                            for key in span_values
                            if key not in {"project_id", "trace_id", "span_id"}
                        },
                    )
                )
                touched.add(trace_id)
                received_count += 1

    for trace_id in touched:
        aggregates = db.execute(
            select(
                func.min(Span.start_time), func.max(Span.end_time), func.count(Span.span_id),
                func.sum(cast(Span.status_code == 2, Integer)),
                func.array_agg(func.distinct(Span.service_name)),
            ).where(Span.project_id == project_id, Span.trace_id == trace_id)
        ).one()
        trace = db.get(Trace, (project_id, trace_id))
        trace.start_time = aggregates[0]
        trace.end_time = aggregates[1]
        trace.span_count = aggregates[2]
        trace.error_count = aggregates[3] or 0
        trace.service_names = sorted(aggregates[4] or [])

    db.commit()
    return Response(
        status_code=200, media_type="application/x-protobuf", content=b"",
        headers={"X-TraceWeaver-Spans-Received": str(received_count)},
    )
