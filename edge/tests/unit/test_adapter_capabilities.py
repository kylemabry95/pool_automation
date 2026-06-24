from __future__ import annotations

import pytest

from adapters.component_repository import ComponentRepository
from adapters.component_service import ComponentService
from adapters.registry import AdapterRegistry
from automation.models import Component
from fixtures.component_simulator import SimulatedAdapter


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
