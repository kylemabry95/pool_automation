from __future__ import annotations

from adapters.base import AdapterMetadata, ComponentAdapter, GPIOMapping


class AdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, ComponentAdapter] = {}
        self._gpio_mappings: dict[str, GPIOMapping] = {}

    def register(self, adapter: ComponentAdapter) -> None:
        self._adapters[adapter.metadata.adapter_type] = adapter

    def get(self, adapter_type: str) -> ComponentAdapter:
        if adapter_type not in self._adapters:
            raise KeyError(f"Unknown adapter type: {adapter_type}")
        return self._adapters[adapter_type]

    def list_metadata(self) -> list[AdapterMetadata]:
        return [adapter.metadata for adapter in self._adapters.values()]

    def register_gpio_mapping(self, mapping: GPIOMapping) -> None:
        if not mapping.is_valid():
            raise ValueError(f"Invalid GPIO pin: {mapping.gpio_pin}")
        key = f"{mapping.pool_id}:{mapping.gpio_pin}"
        if key in self._gpio_mappings:
            raise ValueError(f"GPIO pin {mapping.gpio_pin} already assigned in pool {mapping.pool_id}")
        self._gpio_mappings[key] = mapping

    def get_gpio_mapping(self, pool_id: str, gpio_pin: int) -> GPIOMapping | None:
        return self._gpio_mappings.get(f"{pool_id}:{gpio_pin}")

    def list_gpio_mappings(self, pool_id: str) -> list[GPIOMapping]:
        return [mapping for mapping in self._gpio_mappings.values() if mapping.pool_id == pool_id]
