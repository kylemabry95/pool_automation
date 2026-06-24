from __future__ import annotations

from adapters.registry import AdapterRegistry
from edge.tests.fixtures.component_simulator import SimulatedAdapter


def test_simulator_adapter_exposes_capabilities() -> None:
    registry = AdapterRegistry()
    adapter = SimulatedAdapter("sensor-sim", "sensor", {"read_temp", "read_ph"})
    registry.register(adapter)
    meta = registry.list_metadata()[0]
    assert meta.adapter_type == "sensor-sim"
    assert "read_temp" in meta.capabilities


def test_chlorine_gpio_sensor_and_pump_simulators() -> None:
    registry = AdapterRegistry()
    chlorine_sensor = SimulatedAdapter("chlorine-sensor-sim", "chlorine_sensor", {"read_chlorine"})
    chlorine_pump = SimulatedAdapter("chlorine-pump-sim", "chlorine_pump", {"activate", "deactivate"})

    registry.register(chlorine_sensor)
    registry.register(chlorine_pump)

    metadata = {item.adapter_type: item for item in registry.list_metadata()}
    assert "chlorine-sensor-sim" in metadata
    assert "chlorine-pump-sim" in metadata
    assert "read_chlorine" in metadata["chlorine-sensor-sim"].capabilities
    assert "activate" in metadata["chlorine-pump-sim"].capabilities
