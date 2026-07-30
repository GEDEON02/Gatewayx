"""Middleware components for request lifecycle concerns."""

from __future__ import annotations

import time
from uuid import uuid4

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from gateway.auth import decode_jwt_token, extract_bearer_token
from gateway.limiter import RateLimitExceeded, rate_limiter
from gateway.logger import RequestLogEntry, get_request_logger

PUBLIC_PATHS = {"/health", "/login"}


class RateLimitingMiddleware(BaseHTTPMiddleware):
    """Applies rate limiting to incoming requests."""

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        client_ip = request.client.host if request.client else "127.0.0.1"
        try:
            rate_limiter.allow_request(client_ip)
        except RateLimitExceeded as exc:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": str(exc)},
                headers={"Retry-After": str(exc.retry_after)},
            )
        return await call_next(request)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Logs basic request/response information.

    TODO: Persist structured logs to PostgreSQL for audit and analytics.
    """

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        start = time.perf_counter()
        request_id = str(uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        target_service = request.path_params.get("service_name")
        if target_service is None and request.url.path.startswith("/api/"):
            path_parts = request.url.path.strip("/").split("/")
            if len(path_parts) > 1:
                target_service = path_parts[1]

        get_request_logger().log_request(
            RequestLogEntry.create(
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                client_ip=request.client.host if request.client else None,
                query_params=dict(request.query_params),
                target_service=target_service,
                status_code=response.status_code,
                processing_time_ms=duration_ms,
            )
        )
        return response


class JWTAuthenticationMiddleware(BaseHTTPMiddleware):
    """Validates JWT bearer tokens for protected routes."""

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        if request.url.path in PUBLIC_PATHS:
            return await call_next(request)

        if request.url.path.startswith("/api/"):
            try:
                token = extract_bearer_token(request.headers.get("authorization"))
                request.state.jwt_payload = decode_jwt_token(token)
            except HTTPException as exc:
                return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": exc.detail})

        return await call_next(request)
