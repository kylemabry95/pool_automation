from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from automation.models import ReadingQuality


@dataclass(frozen=True)
class SafetyAlert:
    alert_id: str
    pool_id: str
    severity: str
    category: str
    message: str
    created_at_utc: datetime


class AlertService:
    def __init__(self) -> None:
        self._alerts: list[SafetyAlert] = []

    def emit_blocked_command_alert(self, pool_id: str, reason: str) -> SafetyAlert:
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="critical",
            category="safety",
            message=f"Blocked unsafe command: {reason}",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def emit_stale_chlorine_reading_alert(self, pool_id: str, sensor_id: str, age_seconds: int) -> SafetyAlert:
        """Alert when chlorine reading becomes stale (exceeds timeout)."""
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="high",
            category="sensor_health",
            message=f"Chlorine sensor {sensor_id} reading is stale ({age_seconds}s old). Automatic pump activation blocked.",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def emit_invalid_chlorine_reading_alert(self, pool_id: str, sensor_id: str) -> SafetyAlert:
        """Alert when chlorine reading is invalid."""
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="high",
            category="sensor_health",
            message=f"Chlorine sensor {sensor_id} reported invalid reading. Automatic pump activation blocked.",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def emit_missing_chlorine_reading_alert(self, pool_id: str, sensor_id: str) -> SafetyAlert:
        """Alert when no chlorine reading is available."""
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="high",
            category="sensor_health",
            message=f"Chlorine sensor {sensor_id} has no reading available. Automatic pump activation blocked.",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def emit_chlorine_pump_faulted_alert(self, pool_id: str, pump_id: str, fault_age_seconds: int) -> SafetyAlert:
        """Alert when chlorine pump enters faulted state."""
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="critical",
            category="actuator_health",
            message=f"Chlorine pump {pump_id} is faulted (unresponsive for {fault_age_seconds}s). Manual intervention required.",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def emit_manual_override_blocked_alert(self, pool_id: str, reason: str) -> SafetyAlert:
        """Alert when manual override is requested but blocked by safety policy."""
        alert = SafetyAlert(
            alert_id=f"alert-{len(self._alerts) + 1}",
            pool_id=pool_id,
            severity="warning",
            category="operator_action",
            message=f"Manual chlorine pump override requested but blocked: {reason}. Check sensor status and try again.",
            created_at_utc=datetime.now(UTC),
        )
        self._alerts.append(alert)
        return alert

    def list_alerts(self, pool_id: str) -> list[SafetyAlert]:
        return [item for item in self._alerts if item.pool_id == pool_id]
