"""Reverse proxy logic for forwarding requests to microservices."""

from __future__ import annotations

from fastapi import HTTPException, Request, Response, status
import httpx

from gateway.config import settings
from gateway.load_balancer import load_balancer
from gateway.logger import get_logger
from gateway.service_registry import service_registry

logger = get_logger(__name__)


async def forward_request(request: Request, service_name: str, path: str) -> Response:
    """Forward an incoming request to a selected service instance."""
    if not service_registry.has_service(service_name):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown service")

    instances = service_registry.get_service_instances(service_name)
    if not instances:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"No instances configured for service '{service_name}'",
        )

    target_base_url = load_balancer.select_instance(service_name, instances)
    target_url = f"{target_base_url.rstrip('/')}/{path.lstrip('/')}"

    headers = dict(request.headers)
    headers.pop("host", None)

    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            upstream_response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                params=request.query_params,
                content=await request.body(),
            )
    except httpx.HTTPError as exc:
        logger.exception("Upstream request failed for %s: %s", target_url, exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Upstream service unavailable",
        ) from exc

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers={k: v for k, v in upstream_response.headers.items() if k.lower() != "transfer-encoding"},
    )
