"""Background health monitoring for backend service instances."""

from __future__ import annotations

import asyncio
import logging
import httpx

from gateway.config import settings
from gateway.service_registry import service_registry

logger = logging.getLogger("gateway.health_monitor")

async def _check_instance_health(client: httpx.AsyncClient, service_name: str, base_url: str) -> None:
    health_url = f"{base_url.rstrip('/')}/health"
    try:
        response = await client.get(health_url)
        is_healthy = response.status_code == 200
    except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError):
        is_healthy = False
    except Exception:
        is_healthy = False

    service_registry.update_instance_health(service_name, base_url, is_healthy)
    if not is_healthy:
        logger.warning(f"Service {service_name} instance {base_url} is UNHEALTHY.")
    else:
        logger.debug(f"Service {service_name} instance {base_url} is healthy.")

async def health_monitor_loop() -> None:
    """Continuously check health of all registered instances."""
    logger.info("Starting background health monitor...")
    timeout = httpx.Timeout(timeout=3.0)  # Short timeout for health checks
    async with httpx.AsyncClient(timeout=timeout) as client:
        while True:
            try:
                tasks = []
                for service in service_registry.get_all_services():
                    if not service.enabled:
                        continue
                    for instance in service.instances:
                        tasks.append(_check_instance_health(client, service.name, instance.base_url))
                
                if tasks:
                    await asyncio.gather(*tasks)
            except asyncio.CancelledError:
                logger.info("Health monitor loop cancelled.")
                break
            except Exception as exc:
                logger.error(f"Unexpected error in health monitor loop: {exc}")
            
            await asyncio.sleep(settings.health_check_interval_seconds)
