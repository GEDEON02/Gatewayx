"""Simple User Service for gateway integration testing."""

from fastapi import FastAPI

app = FastAPI(title="User Service", version="0.1.0")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "user"}


@app.get("/users")
async def list_users() -> dict[str, list[dict[str, str]]]:
    """Return a static payload for phase-1 routing checks."""
    return {"users": [{"id": "1", "name": "Alice"}]}
