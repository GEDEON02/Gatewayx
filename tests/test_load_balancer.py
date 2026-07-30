"""Tests for round robin load balancer."""

import pytest

from gateway.load_balancer import load_balancer, NoHealthyInstancesError
from gateway.service_registry import ServiceInstance


@pytest.fixture(autouse=True)
def reset_load_balancer():
    load_balancer._indices.clear()


def test_select_instance_cycles_through_instances():
    instances = [
        ServiceInstance(base_url="http://node1"),
        ServiceInstance(base_url="http://node2"),
    ]
    
    # Cycle 1
    assert load_balancer.select_instance("user", instances) == "http://node1"
    assert load_balancer.select_instance("user", instances) == "http://node2"
    # Cycle 2
    assert load_balancer.select_instance("user", instances) == "http://node1"


def test_select_instance_raises_error_when_empty():
    with pytest.raises(NoHealthyInstancesError) as exc:
        load_balancer.select_instance("user", [])
    
    assert "No healthy instances available" in str(exc.value)


def test_select_instance_handles_changed_instance_list():
    instances_3 = [
        ServiceInstance(base_url="http://node1"),
        ServiceInstance(base_url="http://node2"),
        ServiceInstance(base_url="http://node3"),
    ]
    
    assert load_balancer.select_instance("user", instances_3) == "http://node1"
    assert load_balancer.select_instance("user", instances_3) == "http://node2"
    
    # List shrinks, index should wrap safely
    instances_1 = [ServiceInstance(base_url="http://node1")]
    assert load_balancer.select_instance("user", instances_1) == "http://node1"
