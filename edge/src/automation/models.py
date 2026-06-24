from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ReadingQuality(str, Enum):
    """Quality assessment of a sensor reading for safety decisions."""
    VALID = "valid"
    INVALID = "invalid"
    STALE = "stale"
    MISSING = "missing"


class SensorStatus(str, Enum):
    """Status of a physical sensor."""
    ACTIVE = "active"
    DISCONNECTED = "disconnected"
    INVALID = "invalid"
    STALE = "stale"
    UNKNOWN = "unknown"


class PumpState(str, Enum):
    """State of a chlorine pump actuator."""
    OFF = "off"
    ON = "on"
    FAULTED = "faulted"
    UNKNOWN = "unknown"


@dataclass
class PoolProfile:
    pool_id: str
    name: str
    timezone: str
    policies: dict = field(default_factory=dict)


@dataclass
class Component:
    component_id: str
    pool_id: str
    adapter_type: str
    category: str
    display_name: str
    enabled: bool = True
    capabilities: set[str] = field(default_factory=set)


@dataclass
class AutomationRule:
    rule_id: str
    pool_id: str
    name: str
    trigger_type: str
    trigger_definition: dict
    action_definition: dict
    enabled: bool = True
    priority: int = 100


@dataclass
class ChlorineReading:
    """Represents a chlorine level measurement from a sensor."""
    reading_id: str
    pool_id: str
    sensor_id: str
    value: float | None
    units: str
    measured_at_utc: datetime
    ingested_at_utc: datetime
    quality: ReadingQuality

    def age_seconds(self, reference_time: datetime) -> float:
        """Calculate the age of this reading in seconds."""
        delta = reference_time - self.measured_at_utc
        return delta.total_seconds()

    def is_safe_for_dosing(self) -> bool:
        """Check if this reading is safe to use for pump automation."""
        return self.quality == ReadingQuality.VALID
