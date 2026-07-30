"""FastAPI application entrypoint for the API Gateway."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from gateway.auth import router as auth_router
from gateway.config import settings
from gateway.health import router as health_router
from gateway.middleware import JWTAuthenticationMiddleware, RequestLoggingMiddleware, RateLimitingMiddleware
from gateway.router import router as proxy_router
from gateway.health_monitor import health_monitor_loop


@asynccontextmanager
async def lifespan(app: FastAPI):
    monitor_task = asyncio.create_task(health_monitor_loop())
    yield
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
app.add_middleware(JWTAuthenticationMiddleware)
app.add_middleware(RateLimitingMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(proxy_router)
