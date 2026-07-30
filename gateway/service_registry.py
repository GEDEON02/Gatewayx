"""Service registry for backend service discovery."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from gateway.config import settings


@dataclass(frozen=True, slots=True)
class Service:
    """Service metadata used by the gateway router."""

    name: str
    base_url: str
    enabled: bool = True


class ServiceRegistry:
    """In-memory service registry with service metadata.

    TODO: Replace with dynamic service discovery for production.
    """

    def __init__(self, service_map: Mapping[str, Mapping[str, Any]]) -> None:
        self._services = self._parse_services(service_map)

    def _parse_services(self, service_map: Mapping[str, Mapping[str, Any]]) -> dict[str, Service]:
        parsed_services: dict[str, Service] = {}
        for name, config in service_map.items():
            if "base_url" not in config:
                raise ValueError(f"Service '{name}' missing required 'base_url'")
            parsed_services[name] = Service(
                name=name,
                base_url=str(config["base_url"]),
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


service_registry = ServiceRegistry(settings.services)
