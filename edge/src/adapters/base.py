from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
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


class GPIORole(str, Enum):
    SENSOR = "sensor"
    ACTUATOR = "actuator"


@dataclass(frozen=True)
class GPIOMapping:
    component_id: str
    pool_id: str
    gpio_pin: int
    role: GPIORole
    adapter_type: str
    enabled: bool = True

    def is_valid(self) -> bool:
        return 0 <= self.gpio_pin <= 27


class ComponentAdapter(Protocol):
    metadata: AdapterMetadata

    def execute(self, command_type: str, parameters: dict | None = None) -> AdapterCommandResult: ...
