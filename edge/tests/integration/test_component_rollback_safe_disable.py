from __future__ import annotations

import pytest

from adapters.component_repository import ComponentRepository
from adapters.component_service import ComponentService
from adapters.registry import AdapterRegistry
from automation.models import Component
from edge.tests.fixtures.component_simulator import SimulatedAdapter


def test_failed_registration_safe_disables_component() -> None:
    registry = AdapterRegistry()
    registry.register(SimulatedAdapter("pump-sim", "pump", {"start"}))
    repo = ComponentRepository()
    svc = ComponentService(repo, registry)
    component = Component(
        component_id="c3",
        pool_id="p1",
        adapter_type="pump-sim",
        category="pump",
        display_name="Pump",
        capabilities={"start"},
    )
    with pytest.raises(RuntimeError):
        svc.register_with_rollback(component, should_fail_init=True)
    assert repo.get("c3").enabled is False


def test_chlorine_gpio_onboarding_rollback_safe_disables_component() -> None:
    registry = AdapterRegistry()
    registry.register(SimulatedAdapter("chlorine-pump-sim", "chlorine_pump", {"activate"}))
    repo = ComponentRepository()
    svc = ComponentService(repo, registry)
    component = Component(
        component_id="chlorine-pump-1",
        pool_id="pool-a",
        adapter_type="chlorine-pump-sim",
        category="chlorine_pump",
        display_name="Chlorine Pump",
        capabilities={"activate"},
    )

    with pytest.raises(RuntimeError):
        svc.register_with_rollback(component, should_fail_init=True)

    assert repo.get("chlorine-pump-1").enabled is False
