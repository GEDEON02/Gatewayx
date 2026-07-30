from collections.abc import Iterator

# pyrefly: ignore [missing-import]
import pytest

from gateway.router import resolve_target_url
from gateway.service_registry import service_registry


@pytest.fixture(autouse=True)
def restore_service_registry() -> Iterator[None]:
    original_services = {
        service.name: {"instances": [inst.base_url for inst in service.instances], "enabled": service.enabled}
        for service in service_registry.get_all_services()
    }
    yield
    service_registry.replace_services(original_services)


def test_registry_returns_correct_service() -> None:
    service_registry.replace_services(
        {
            "user": {"instances": ["http://localhost:8001"], "enabled": True},
            "product": {"instances": ["http://localhost:8002"], "enabled": True},
        }
    )

    service = service_registry.get_service("user")

    assert service is not None
    assert service.name == "user"
    assert service.instances[0].base_url == "http://localhost:8001"
    assert service.enabled is True


def test_router_constructs_correct_backend_url() -> None:
    service_registry.replace_services({"user": {"instances": ["http://localhost:8001"], "enabled": True}})

    resolved_url = resolve_target_url(service_name="user", path="profile")

    assert resolved_url == "http://localhost:8001/profile"


def test_multiple_services_route_correctly() -> None:
    service_registry.replace_services(
        {
            "user": {"instances": ["http://localhost:8001"], "enabled": True},
            "product": {"instances": ["http://localhost:8002"], "enabled": True},
            "order": {"instances": ["http://localhost:8003"], "enabled": True},
        }
    )

    assert resolve_target_url(service_name="user", path="profile") == "http://localhost:8001/profile"
    assert resolve_target_url(service_name="product", path="products") == "http://localhost:8002/products"
    assert resolve_target_url(service_name="order", path="orders") == "http://localhost:8003/orders"
