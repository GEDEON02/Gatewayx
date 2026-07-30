"""Round-robin load balancer."""

from __future__ import annotations

from threading import Lock
from typing import Dict

from gateway.service_registry import ServiceInstance


class NoHealthyInstancesError(Exception):
    """Raised when a service has no healthy instances available."""
    pass


class RoundRobinLoadBalancer:
    """Thread-safe round-robin load balancer keyed by service name."""

    def __init__(self) -> None:
        self._indices: Dict[str, int] = {}
        self._lock = Lock()

    def select_instance(self, service_name: str, instances: list[ServiceInstance]) -> str:
        """Select the next healthy instance using round-robin."""
        if not instances:
            raise NoHealthyInstancesError(f"No healthy instances available for service '{service_name}'")

        with self._lock:
            if service_name not in self._indices:
                self._indices[service_name] = 0

            current_index = self._indices[service_name]
            
            if current_index >= len(instances):
                current_index = 0

            selected_instance = instances[current_index]
            
            self._indices[service_name] = (current_index + 1) % len(instances)
            
            return selected_instance.base_url


load_balancer = RoundRobinLoadBalancer()
