"""FastAPI application entrypoint for the API Gateway."""

from __future__ import annotations

from fastapi import FastAPI

from gateway.config import settings
from gateway.health import router as health_router
from gateway.middleware import RequestLoggingMiddleware
from gateway.router import router as proxy_router

app = FastAPI(title=settings.app_name, version=settings.app_version)
app.add_middleware(RequestLoggingMiddleware)
app.include_router(health_router)
app.include_router(proxy_router)
