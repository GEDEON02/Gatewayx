"""Routing definitions for gateway endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response

from gateway.auth import require_auth
from gateway.limiter import rate_limiter
from gateway.proxy import forward_request

router = APIRouter(prefix="/api", tags=["proxy"])


@router.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def proxy_to_service(
    request: Request,
    service_name: str,
    path: str,
    _auth: None = Depends(require_auth),
) -> Response:
    """Proxy endpoint that forwards requests to backend services."""
    # TODO: Use richer keys (tenant/user/api key) once auth claims are enforced.
    limiter_key = request.client.host if request.client else "anonymous"
    if not rate_limiter.allow_request(limiter_key):
        return Response(status_code=429, content="Rate limit exceeded")

    return await forward_request(request=request, service_name=service_name, path=path)
