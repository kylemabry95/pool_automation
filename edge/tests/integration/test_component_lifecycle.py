from __future__ import annotations

import pytest

from adapters.component_repository import ComponentRepository
from adapters.component_service import ComponentService
from adapters.registry import AdapterRegistry
from automation.models import Component
from edge.tests.fixtures.component_simulator import SimulatedAdapter


def test_component_add_disable_remove_flow() -> None:
    registry = AdapterRegistry()
    registry.register(SimulatedAdapter("heater-sim", "heater", {"set_temp"}))
    repo = ComponentRepository()
    svc = ComponentService(repo, registry)
    component = Component(
        component_id="c1",
        pool_id="p1",
        adapter_type="heater-sim",
        category="heater",
        display_name="Spa Heater",
        capabilities={"set_temp"},
    )
    svc.register(component)
    assert len(repo.list_for_pool("p1")) == 1
    svc.disable("c1")
    assert repo.get("c1").enabled is False
    svc.remove("c1")
    assert repo.list_for_pool("p1") == []


def test_cannot_remove_enabled_component() -> None:
    registry = AdapterRegistry()
    registry.register(SimulatedAdapter("pump-sim", "pump", {"start"}))
    repo = ComponentRepository()
    svc = ComponentService(repo, registry)
    svc.register(
        Component(
            component_id="c2",
            pool_id="p1",
            adapter_type="pump-sim",
            category="pump",
            display_name="Main Pump",
            capabilities={"start"},
        )
    )
    with pytest.raises(ValueError):
        svc.remove("c2")
