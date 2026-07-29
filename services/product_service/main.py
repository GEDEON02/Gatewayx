"""Simple Product Service for gateway integration testing."""

from fastapi import FastAPI

app = FastAPI(title="Product Service", version="0.1.0")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "product"}


@app.get("/products")
async def list_products() -> dict[str, list[dict[str, str]]]:
    """Return a static payload for phase-1 routing checks."""
    return {"products": [{"id": "100", "name": "Notebook"}]}
