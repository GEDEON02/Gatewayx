"""Tests for rate limiting feature."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from gateway.config import settings
from gateway.limiter import rate_limiter
from gateway.middleware import RateLimitingMiddleware


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Reset the rate limiter before each test."""
    rate_limiter._counts.clear()
    settings.rate_limit = 2
    settings.rate_window_seconds = 60
    yield
    settings.rate_limit = 100


def _build_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RateLimitingMiddleware)

    @app.get("/test")
    async def test_endpoint() -> dict[str, str]:
        return {"status": "ok"}
    return app


def test_rate_limiter_allows_requests_under_limit():
    client = TestClient(_build_app())
    assert client.get("/test").status_code == 200
    assert client.get("/test").status_code == 200


def test_rate_limiter_returns_429_when_limit_exceeded():
    client = TestClient(_build_app())
    client.get("/test")
    client.get("/test")
    response = client.get("/test")
    
    assert response.status_code == 429
    assert "Rate limit exceeded" in response.json()["detail"]
    assert "Retry-After" in response.headers
    assert int(response.headers["Retry-After"]) > 0
