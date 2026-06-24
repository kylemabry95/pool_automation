from __future__ import annotations

from adapters.base import AdapterMetadata, ComponentAdapter


class AdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, ComponentAdapter] = {}

    def register(self, adapter: ComponentAdapter) -> None:
        self._adapters[adapter.metadata.adapter_type] = adapter

    def get(self, adapter_type: str) -> ComponentAdapter:
        if adapter_type not in self._adapters:
            raise KeyError(f"Unknown adapter type: {adapter_type}")
        return self._adapters[adapter_type]

    def list_metadata(self) -> list[AdapterMetadata]:
        return [adapter.metadata for adapter in self._adapters.values()]
