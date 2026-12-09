from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import health, otlp, projects, traces

app = FastAPI(
    title="TraceWeaver API",
    description="Distributed event intelligence and trace investigation API.",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Project-ID"],
)

app.include_router(health.router)
app.include_router(projects.router)
app.include_router(otlp.router)
app.include_router(traces.router)


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "TraceWeaver API", "status": "ok", "docs": "/docs"}
