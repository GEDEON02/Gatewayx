from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from gateway.auth import router as auth_router
from gateway.config import settings
from gateway.middleware import JWTAuthenticationMiddleware


def _build_token(*, expired: bool = False) -> str:
    expiry = datetime.now(UTC) - timedelta(minutes=5) if expired else datetime.now(UTC) + timedelta(minutes=5)
    return jwt.encode(
        {"sub": "gateway-user", "role": "reader", "exp": expiry},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def _build_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(JWTAuthenticationMiddleware)
    app.include_router(auth_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/user/profile")
    async def protected(request: Request) -> dict[str, str]:
        payload = getattr(request.state, "jwt_payload", {})
        return {"sub": payload.get("sub", "")}

    return app


def test_public_routes_are_accessible_without_token() -> None:
    client = TestClient(_build_app())

    assert client.get("/health").status_code == 200
    assert client.get("/login").status_code == 200


def test_protected_route_requires_bearer_token() -> None:
    client = TestClient(_build_app())

    response = client.get("/api/user/profile")

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing Authorization header"


def test_protected_route_rejects_invalid_token() -> None:
    client = TestClient(_build_app())

    response = client.get("/api/user/profile", headers={"Authorization": f"{'Bearer'} invalid.token"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_protected_route_rejects_expired_token() -> None:
    client = TestClient(_build_app())
    token = _build_token(expired=True)

    response = client.get("/api/user/profile", headers={"Authorization": f"{'Bearer'} {token}"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Token expired"


def test_protected_route_accepts_valid_token_and_attaches_payload() -> None:
    client = TestClient(_build_app())
    token = _build_token()

    response = client.get("/api/user/profile", headers={"Authorization": f"{'Bearer'} {token}"})

    assert response.status_code == 200
    assert response.json() == {"sub": "gateway-user"}
