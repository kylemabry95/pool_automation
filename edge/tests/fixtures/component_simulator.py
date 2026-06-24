from __future__ import annotations

from adapters.base import AdapterCommandResult, AdapterMetadata


class SimulatedAdapter:
    def __init__(self, adapter_type: str, category: str, capabilities: set[str]) -> None:
        self.metadata = AdapterMetadata(adapter_type=adapter_type, category=category, capabilities=capabilities)
        self.calls: list[tuple[str, dict | None]] = []

    def execute(self, command_type: str, parameters: dict | None = None) -> AdapterCommandResult:
        self.calls.append((command_type, parameters))
        return AdapterCommandResult(success=True, data={"command": command_type})
