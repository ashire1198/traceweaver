from fastapi import FastAPI

from app.routers import health, otlp, projects, traces

app = FastAPI(
    title="TraceWeaver API",
    description="Distributed event intelligence and trace investigation API.",
    version="0.2.0",
)

app.include_router(health.router)
app.include_router(projects.router)
app.include_router(otlp.router)
app.include_router(traces.router)


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "TraceWeaver API", "status": "ok", "docs": "/docs"}
