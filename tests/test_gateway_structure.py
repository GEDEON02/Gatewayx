from fastapi.testclient import TestClient

from gateway.main import app as gateway_app
from services.order_service.main import app as order_app
from services.product_service.main import app as product_app
from services.user_service.main import app as user_app


def test_gateway_health_endpoint() -> None:
    client = TestClient(gateway_app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_microservices_health_endpoints() -> None:
    for service_app in (user_app, product_app, order_app):
        client = TestClient(service_app)
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "ok"
