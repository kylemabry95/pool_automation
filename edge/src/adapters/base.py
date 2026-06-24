from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class AdapterCommandResult:
    success: bool
    reason: str | None = None
    data: dict | None = None


@dataclass(frozen=True)
class AdapterMetadata:
    adapter_type: str
    category: str
    capabilities: set[str] = field(default_factory=set)


class ComponentAdapter(Protocol):
    metadata: AdapterMetadata

    def execute(self, command_type: str, parameters: dict | None = None) -> AdapterCommandResult: ...
