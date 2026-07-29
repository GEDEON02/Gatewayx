"""Routing definitions for gateway endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, Response, status

from gateway.proxy import forward_request
from gateway.service_registry import service_registry

router = APIRouter(prefix="/api", tags=["proxy"])


def resolve_target_url(service_name: str, path: str) -> str:
    """Resolve a destination URL for an upstream service request."""
    if not service_registry.has_service(service_name):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown service")

    instances = service_registry.get_service_instances(service_name)
    if not instances:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"No instances configured for service '{service_name}'",
        )

    # TODO(Phase 3): Select service instances through a load-balancing policy.
    target_base_url = instances[0]
    return f"{target_base_url.rstrip('/')}/{path.lstrip('/')}"


@router.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def proxy_to_service(request: Request, service_name: str, path: str) -> Response:
    """Proxy endpoint that forwards requests to backend services."""
    # TODO(Phase 3): Apply JWT authentication before forwarding requests.
    # TODO(Phase 3): Apply rate limiting before forwarding requests.
    target_url = resolve_target_url(service_name=service_name, path=path)
    return await forward_request(request=request, target_url=target_url)
