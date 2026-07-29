"""Authentication helpers for gateway requests."""

from __future__ import annotations

from fastapi import Header, HTTPException, status

from gateway.config import settings


def extract_bearer_token(authorization: str | None) -> str:
    """Extract a bearer token from Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    return authorization.split(" ", maxsplit=1)[1]


async def require_auth(authorization: str | None = Header(default=None)) -> None:
    """Placeholder auth dependency.

    TODO: Validate and decode JWT claims with strict expiry/audience checks.
    """
    if not settings.auth_enabled:
        return

    token = extract_bearer_token(authorization)
    if not token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Empty bearer token",
        )
