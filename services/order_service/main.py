"""Simple Order Service for gateway integration testing."""

from fastapi import FastAPI

app = FastAPI(title="Order Service", version="0.1.0")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "order"}


@app.get("/orders")
async def list_orders() -> dict[str, list[dict[str, str]]]:
    """Return a static payload for phase-1 routing checks."""
    return {"orders": [{"id": "500", "status": "created"}]}
