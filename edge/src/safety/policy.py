from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, Union

from automation.models import ChlorineReading, ReadingQuality


@dataclass(frozen=True)
class SafetyDecision:
    approved: bool
    reason: str | None = None


class SafetyPolicyEvaluator:
    def __init__(self, stale_sensor_seconds: int = 120) -> None:
        self.stale_sensor_seconds = stale_sensor_seconds
        self.stale_timeout_seconds = 300  # Chlorine-specific: 5 minutes

    def evaluate(
        self,
        command_type: str,
        sensor_timestamp: datetime | None = None,
        emergency_stop: bool = False,
        reading: ChlorineReading | None = None,
    ) -> SafetyDecision:
        """
        Evaluate if a command is safe to execute.
        
        Args:
            command_type: Type of command (e.g., 'activate_chlorine_pump')
            sensor_timestamp: Legacy timestamp-based sensor check (deprecated, use reading parameter)
            emergency_stop: If True, blocks all commands
            reading: ChlorineReading object for modern chlorine safety evaluation
        """
        if emergency_stop:
            return SafetyDecision(approved=False, reason="emergency_stop_active")
        
        # Chlorine-specific safety evaluation (new approach)
        if reading is not None:
            if command_type in {"activate_chlorine_pump", "manual_override_chlorine_pump"}:
                # Block activation if reading is not safe for dosing
                if not reading.is_safe_for_dosing():
                    return SafetyDecision(approved=False, reason="reading_not_safe_for_dosing")
                return SafetyDecision(approved=True)
        
        # Legacy sensor timestamp-based evaluation (for backward compatibility)
        if command_type in {"set_heater", "dose_chlorine", "open_valve"}:
            if sensor_timestamp is None:
                return SafetyDecision(approved=False, reason="missing_sensor")
            max_age = timedelta(seconds=self.stale_sensor_seconds)
            if datetime.now(UTC) - sensor_timestamp > max_age:
                return SafetyDecision(approved=False, reason="stale_sensor")
        return SafetyDecision(approved=True)
