from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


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

    def list_alerts(self, pool_id: str) -> list[SafetyAlert]:
        return [item for item in self._alerts if item.pool_id == pool_id]
