"""Simple round-robin load balancer."""

from __future__ import annotations

from collections import defaultdict
from itertools import cycle
from threading import Lock
from typing import Dict, Iterable


class RoundRobinLoadBalancer:
    """Round-robin balancer keyed by service name."""

    def __init__(self) -> None:
        self._cycles: Dict[str, cycle] = {}
        self._lock = Lock()

    def _build_cycle(self, service_name: str, instances: Iterable[str]) -> None:
        self._cycles[service_name] = cycle(instances)

    def select_instance(self, service_name: str, instances: list[str]) -> str:
        if not instances:
            raise ValueError("No service instances available")

        with self._lock:
            if service_name not in self._cycles:
                self._build_cycle(service_name, instances)
            return next(self._cycles[service_name])


load_balancer = RoundRobinLoadBalancer()
