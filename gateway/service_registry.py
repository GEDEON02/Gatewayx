"""Service registry for backend service discovery."""

from __future__ import annotations

from typing import Dict, List

from gateway.config import settings


class ServiceRegistry:
    """In-memory service registry.

    TODO: Replace with dynamic service discovery for production.
    """

    def __init__(self, service_map: Dict[str, List[str]]) -> None:
        self._service_map = service_map

    def has_service(self, service_name: str) -> bool:
        return service_name in self._service_map

    def get_service_instances(self, service_name: str) -> List[str]:
        return self._service_map.get(service_name, [])


service_registry = ServiceRegistry(settings.services)
