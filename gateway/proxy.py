"""Reverse proxy logic for forwarding requests to microservices."""

from __future__ import annotations

from collections.abc import Mapping

from fastapi import HTTPException, Request, Response, status
import httpx

from gateway.config import settings

HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
    "host",
}


def _filter_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Remove hop-by-hop headers before forwarding or returning responses."""
    return {key: value for key, value in headers.items() if key.lower() not in HOP_BY_HOP_HEADERS}


def build_http_client() -> httpx.AsyncClient:
    """Build an HTTPX client configured with gateway request timeouts."""
    timeout = httpx.Timeout(timeout=settings.request_timeout_seconds)
    return httpx.AsyncClient(timeout=timeout)


async def forward_request(request: Request, target_url: str) -> Response:
    """Forward an incoming request to a resolved upstream URL."""
    request_headers = _filter_headers(request.headers)
    request_body = await request.body()

    try:
        async with build_http_client() as client:
            upstream_response = await client.request(
                method=request.method,
                url=target_url,
                headers=request_headers,
                params=request.query_params,
                content=request_body,
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Upstream service timed out",
        ) from exc
    except (httpx.ConnectError, httpx.NetworkError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Upstream service unavailable",
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gateway request forwarding failed",
        ) from exc

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=_filter_headers(upstream_response.headers),
    )
