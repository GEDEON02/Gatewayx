"""Reverse proxy behavior tests for phase 2."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from collections.abc import Iterator

import httpx
import jwt
import pytest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from gateway.main import app as gateway_app
from gateway import proxy as proxy_module
from gateway.config import settings
from gateway.service_registry import service_registry


@pytest.fixture
def gateway_client() -> Iterator[TestClient]:
    """Provide a synchronous test client for the gateway app."""
    with TestClient(gateway_app) as client:
        yield client


@pytest.fixture(autouse=True)
def restore_service_registry() -> Iterator[None]:
    """Reset service registry mappings after each test."""
    original_services = {
        service.name: {"instances": [inst.base_url for inst in service.instances], "enabled": service.enabled}
        for service in service_registry.get_all_services()
    }
    yield
    service_registry.replace_services(original_services)


def _build_backend_app() -> FastAPI:
    """Build a backend app that echoes received request data."""
    app = FastAPI()

    @app.api_route("/{path:path}", methods=["GET", "POST"])
    async def echo(path: str, request: Request) -> JSONResponse:
        body = await request.body()
        parsed_body: dict[str, str] | dict[str, object] | None = None
        if body:
            try:
                parsed_body = json.loads(body.decode())
            except json.JSONDecodeError:
                parsed_body = {"raw": body.decode()}

        return JSONResponse(
            {
                "method": request.method,
                "path": f"/{path}",
                "query": dict(request.query_params),
                "headers": {"x-trace-id": request.headers.get("x-trace-id")},
                "body": parsed_body,
            }
        )

    return app


def _patch_backend_client(monkeypatch: pytest.MonkeyPatch, app: FastAPI) -> None:
    """Patch proxy client construction to send requests to a local ASGI app."""

    def _build_client() -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://backend")

    monkeypatch.setattr(proxy_module, "build_http_client", _build_client)


def _auth_headers() -> dict[str, str]:
    token = jwt.encode(
        {"sub": "test-user", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    return {"Authorization": f"{'Bearer'} {token}"}


def test_get_request_forwarding(gateway_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    backend_app = _build_backend_app()
    _patch_backend_client(monkeypatch, backend_app)
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    response = gateway_client.get(
        "/api/user/health",
        headers={"x-trace-id": "trace-123", **_auth_headers()},
    )

    assert response.status_code == 200
    assert response.json() == {
        "method": "GET",
        "path": "/health",
        "query": {},
        "headers": {"x-trace-id": "trace-123"},
        "body": None,
    }


def test_post_request_forwarding(gateway_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    backend_app = _build_backend_app()
    _patch_backend_client(monkeypatch, backend_app)
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    payload = {"name": "Alice"}
    response = gateway_client.post("/api/user/users", json=payload, headers=_auth_headers())

    assert response.status_code == 200
    assert response.json()["method"] == "POST"
    assert response.json()["path"] == "/users"
    assert response.json()["body"] == payload


def test_query_parameter_forwarding(gateway_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    backend_app = _build_backend_app()
    _patch_backend_client(monkeypatch, backend_app)
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    response = gateway_client.get("/api/user/search", params={"q": "alice", "limit": "2"}, headers=_auth_headers())

    assert response.status_code == 200
    assert response.json()["query"] == {"q": "alice", "limit": "2"}


def test_unknown_service_returns_404(gateway_client: TestClient) -> None:
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    response = gateway_client.get("/api/unknown/health", headers=_auth_headers())

    assert response.status_code == 404
    assert response.json()["detail"] == "Unknown service"


def test_backend_unavailable_returns_503(gateway_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def _build_unavailable_client() -> httpx.AsyncClient:
        async def _handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("backend unavailable", request=request)

        transport = httpx.MockTransport(_handler)
        return httpx.AsyncClient(transport=transport)

    monkeypatch.setattr(proxy_module, "build_http_client", _build_unavailable_client)
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    response = gateway_client.get("/api/user/health", headers=_auth_headers())

    assert response.status_code == 503
    assert response.json()["detail"] == "Upstream service unavailable"


def test_malformed_route_returns_400(gateway_client: TestClient) -> None:
    service_registry.replace_services({"user": {"base_url": "http://backend", "enabled": True}})

    response = gateway_client.get("/api/user", headers=_auth_headers())

    assert response.status_code == 400
    assert response.json()["detail"] == "Malformed route"
