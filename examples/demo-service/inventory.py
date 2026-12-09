from fastapi import FastAPI

app = FastAPI(title="TraceWeaver Demo Inventory")


@app.get("/health")
def health():
    return {"status": "ok", "service": "inventory"}


@app.get("/inventory/{item_id}")
def inventory(item_id: str):
    return {"item_id": item_id, "available": True, "quantity": 17}
