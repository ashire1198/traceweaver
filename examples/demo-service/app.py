import os
import time

import httpx
from fastapi import FastAPI

app = FastAPI(title="TraceWeaver Demo Checkout")
inventory_url = os.getenv("INVENTORY_URL", "http://inventory:8081")


@app.get("/health")
def health():
    return {"status": "ok", "service": "checkout"}


@app.get("/checkout")
async def checkout():
    # A short deterministic pause makes the child span visible in the waterfall.
    time.sleep(0.025)
    async with httpx.AsyncClient(timeout=3) as client:
        response = await client.get(f"{inventory_url}/inventory/item-42")
        response.raise_for_status()
    return {"order_id": "demo-order-42", "inventory": response.json(), "status": "accepted"}
