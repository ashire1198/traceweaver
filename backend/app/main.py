from fastapi import FastAPI

from app.routers import health, otlp

app = FastAPI(
    title="TraceWeaver API",
    description="Distributed event intelligence and trace investigation API.",
    version="0.1.0",
)

app.include_router(health.router)
app.include_router(otlp.router)


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "TraceWeaver API", "status": "ok", "docs": "/docs"}
