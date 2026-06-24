from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class SafetyDecision:
    approved: bool
    reason: str | None = None


class SafetyPolicyEvaluator:
    def __init__(self, stale_sensor_seconds: int = 120) -> None:
        self.stale_sensor_seconds = stale_sensor_seconds

    def evaluate(
        self,
        command_type: str,
        sensor_timestamp: datetime | None,
        emergency_stop: bool = False,
    ) -> SafetyDecision:
        if emergency_stop:
            return SafetyDecision(approved=False, reason="emergency_stop_active")
        if command_type in {"set_heater", "dose_chlorine", "open_valve"}:
            if sensor_timestamp is None:
                return SafetyDecision(approved=False, reason="missing_sensor")
            max_age = timedelta(seconds=self.stale_sensor_seconds)
            if datetime.now(UTC) - sensor_timestamp > max_age:
                return SafetyDecision(approved=False, reason="stale_sensor")
        return SafetyDecision(approved=True)
