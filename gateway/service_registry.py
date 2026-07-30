"""Service registry for backend service discovery."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from gateway.config import settings


@dataclass(slots=True)
class ServiceInstance:
    """A specific instance of a backend service."""
    base_url: str
    is_healthy: bool = True


@dataclass(frozen=True, slots=True)
class Service:
    """Service metadata used by the gateway router."""

    name: str
    instances: list[ServiceInstance]
    enabled: bool = True

    def get_healthy_instances(self) -> list[ServiceInstance]:
        return [inst for inst in self.instances if inst.is_healthy]


class ServiceRegistry:
    """In-memory service registry with service metadata.

    TODO: Replace with dynamic service discovery for production.
    """

    def __init__(self, service_map: Mapping[str, Mapping[str, Any]]) -> None:
        self._services = self._parse_services(service_map)

    def _parse_services(self, service_map: Mapping[str, Mapping[str, Any]]) -> dict[str, Service]:
        parsed_services: dict[str, Service] = {}
        for name, config in service_map.items():
            if "instances" not in config:
                # Fallback for old tests that might use 'base_url'
                instances = [config["base_url"]] if "base_url" in config else []
                if not instances:
                    raise ValueError(f"Service '{name}' missing required 'instances'")
            else:
                instances = config["instances"]
                
            parsed_services[name] = Service(
                name=name,
                instances=[ServiceInstance(base_url=str(url)) for url in instances],
                enabled=bool(config.get("enabled", True)),
            )
        return parsed_services

    def get_service(self, name: str) -> Service | None:
        return self._services.get(name)

    def get_all_services(self) -> list[Service]:
        return list(self._services.values())

    def service_exists(self, name: str) -> bool:
        return name in self._services

    def replace_services(self, service_map: Mapping[str, Mapping[str, Any]]) -> None:
        self._services = self._parse_services(service_map)

    def update_instance_health(self, service_name: str, base_url: str, is_healthy: bool) -> None:
        """Update the health status of a specific service instance."""
        service = self.get_service(service_name)
        if service:
            for instance in service.instances:
                if instance.base_url == base_url:
                    instance.is_healthy = is_healthy


service_registry = ServiceRegistry(settings.services)
