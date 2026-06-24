from __future__ import annotations

from adapters.registry import AdapterRegistry
from fixtures.component_simulator import SimulatedAdapter


def test_simulator_adapter_exposes_capabilities() -> None:
    registry = AdapterRegistry()
    adapter = SimulatedAdapter("sensor-sim", "sensor", {"read_temp", "read_ph"})
    registry.register(adapter)
    meta = registry.list_metadata()[0]
    assert meta.adapter_type == "sensor-sim"
    assert "read_temp" in meta.capabilities
