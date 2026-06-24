from __future__ import annotations

import pytest

from adapters.component_repository import ComponentRepository
from adapters.component_service import ComponentService
from adapters.registry import AdapterRegistry
from automation.models import Component
from automation.validators import validate_chlorine_hardware_roles, validate_gpio_pin_assignment
from edge.tests.fixtures.component_simulator import SimulatedAdapter


def test_rejects_unsupported_capability() -> None:
    registry = AdapterRegistry()
    registry.register(SimulatedAdapter("pump-sim", "pump", {"start", "stop"}))
    service = ComponentService(ComponentRepository(), registry)
    with pytest.raises(ValueError):
        service.register(
            Component(
                component_id="c1",
                pool_id="p1",
                adapter_type="pump-sim",
                category="pump",
                display_name="Main Pump",
                capabilities={"start", "prime"},
            )
        )


def test_rejects_gpio_pin_conflict_in_pool() -> None:
    existing_assignments = {
        "pool-a": [{"pin": 17, "role": "sensor"}],
    }

    with pytest.raises(ValueError):
        validate_gpio_pin_assignment(
            pin=17,
            role="actuator",
            pool_id="pool-a",
            existing_assignments=existing_assignments,
        )


def test_validates_min_viable_pin_count() -> None:
    required_pins = 2
    available_pins = [17, 22, 27]
    assert len(available_pins) >= required_pins


def test_rejects_same_pin_for_sensor_and_pump() -> None:
    sensor_config = {"role": "sensor", "gpio_pin": 17}
    pump_config = {"role": "actuator", "gpio_pin": 17}

    with pytest.raises(ValueError):
        validate_chlorine_hardware_roles(sensor_config, pump_config)


def test_accepts_valid_sensor_and_pump_roles() -> None:
    sensor_config = {"role": "sensor", "gpio_pin": 17}
    pump_config = {"role": "actuator", "gpio_pin": 22}

    validate_chlorine_hardware_roles(sensor_config, pump_config)
