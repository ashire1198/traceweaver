import uuid

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Span, Trace

router = APIRouter(prefix="/v1", tags=["traces"])


def require_project(project_id: uuid.UUID | None) -> uuid.UUID:
    if project_id is None:
        raise HTTPException(status_code=400, detail="X-Project-ID header is required")
    return project_id


@router.get("/traces")
def list_traces(
    project_id: uuid.UUID | None = Header(default=None, alias="X-Project-ID"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    project_id = require_project(project_id)
    rows = db.scalars(
        select(Trace).where(Trace.project_id == project_id)
        .order_by(Trace.start_time.desc()).limit(limit).offset(offset)
    ).all()
    return {
        "items": [
            {
                "trace_id": row.trace_id,
                "start_time": row.start_time,
                "end_time": row.end_time,
                "duration_ms": (row.end_time - row.start_time).total_seconds() * 1000,
                "span_count": row.span_count,
                "error_count": row.error_count,
                "service_names": row.service_names,
            }
            for row in rows
        ],
        "limit": limit,
        "offset": offset,
    }


@router.get("/traces/{trace_id}/spans")
def get_trace_spans(
    trace_id: str,
    project_id: uuid.UUID | None = Header(default=None, alias="X-Project-ID"),
    db: Session = Depends(get_db),
) -> dict:
    project_id = require_project(project_id)
    trace = db.get(Trace, (project_id, trace_id.lower()))
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    spans = db.scalars(
        select(Span).where(Span.project_id == project_id, Span.trace_id == trace_id.lower())
        .order_by(Span.start_time.asc())
    ).all()
    return {
        "trace_id": trace.trace_id,
        "spans": [
            {
                "span_id": span.span_id,
                "parent_span_id": span.parent_span_id,
                "service_name": span.service_name,
                "name": span.name,
                "kind": span.kind,
                "start_time": span.start_time,
                "end_time": span.end_time,
                "duration_ms": span.duration_ms,
                "status_code": span.status_code,
                "attributes": span.attributes,
            }
            for span in spans
        ],
    }
