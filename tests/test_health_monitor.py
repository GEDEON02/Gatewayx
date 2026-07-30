"""Tests for health monitoring feature."""

import pytest
import httpx
from unittest.mock import MagicMock

from gateway.health_monitor import _check_instance_health
from gateway.service_registry import service_registry

@pytest.mark.anyio
async def test_check_instance_health_marks_healthy_on_200():
    client_mock = MagicMock(spec=httpx.AsyncClient)
    response_mock = MagicMock()
    response_mock.status_code = 200
    # Simulate async return value
    async def _mock_get(*args, **kwargs):
        return response_mock
    client_mock.get = _mock_get
    
    service_registry.replace_services({"user": {"instances": ["http://test"]}})
    
    await _check_instance_health(client_mock, "user", "http://test")
    
    healthy_instances = service_registry.get_service("user").get_healthy_instances()
    assert len(healthy_instances) == 1
    assert healthy_instances[0].base_url == "http://test"

@pytest.mark.anyio
async def test_check_instance_health_marks_unhealthy_on_timeout():
    client_mock = MagicMock(spec=httpx.AsyncClient)
    async def _mock_get(*args, **kwargs):
        raise httpx.TimeoutException("Timeout")
    client_mock.get = _mock_get
    
    service_registry.replace_services({"user": {"instances": ["http://test"]}})
    
    await _check_instance_health(client_mock, "user", "http://test")
    
    healthy_instances = service_registry.get_service("user").get_healthy_instances()
    assert len(healthy_instances) == 0

@pytest.mark.anyio
async def test_check_instance_health_marks_unhealthy_on_500():
    client_mock = MagicMock(spec=httpx.AsyncClient)
    response_mock = MagicMock()
    response_mock.status_code = 500
    async def _mock_get(*args, **kwargs):
        return response_mock
    client_mock.get = _mock_get
    
    service_registry.replace_services({"user": {"instances": ["http://test"]}})
    
    await _check_instance_health(client_mock, "user", "http://test")
    
    healthy_instances = service_registry.get_service("user").get_healthy_instances()
    assert len(healthy_instances) == 0
