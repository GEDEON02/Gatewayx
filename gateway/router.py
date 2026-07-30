"""Routing definitions for gateway endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, Response, status

from gateway.proxy import forward_request
from gateway.service_registry import service_registry

router = APIRouter(prefix="/api", tags=["proxy"])


def _validate_route_segments(service_name: str, path: str) -> None:
    """Validate required dynamic route segments."""
    if not service_name or not path.strip("/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Malformed route")


def resolve_target_url(service_name: str, path: str) -> str:
    """Resolve a destination URL for an upstream service request."""
    _validate_route_segments(service_name=service_name, path=path)
    if not service_registry.service_exists(service_name):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown service")

    service = service_registry.get_service(service_name)
    if service is None or not service.enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown service")

    # TODO(Phase 3): Integrate service health checks before selecting an upstream service.
    # TODO(Phase 3): Select service instances through a load-balancing policy.
    target_base_url = service.base_url
    return f"{target_base_url.rstrip('/')}/{path.lstrip('/')}"


@router.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def proxy_to_service(request: Request, service_name: str, path: str) -> Response:
    """Proxy endpoint that forwards requests to backend services."""
    # TODO(Phase 3): Apply JWT authentication before forwarding requests.
    # TODO(Phase 3): Apply rate limiting before forwarding requests.
    target_url = resolve_target_url(service_name=service_name, path=path)
    return await forward_request(request=request, target_url=target_url)


@router.api_route("/{service_name}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def malformed_proxy_route(service_name: str) -> Response:
    """Return a consistent client error for malformed proxy routes."""
    _validate_route_segments(service_name=service_name, path="")
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Malformed route")
