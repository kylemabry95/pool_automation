from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class TelemetryRetentionPolicy:
    """Retention policy for chlorine telemetry data."""
    days_to_keep: int = 30
    alert_days_to_keep: int = 90


class TelemetryRetentionService:
    """Applies telemetry retention for chlorine events and readings."""

    def __init__(self, policy: TelemetryRetentionPolicy | None = None) -> None:
        self.policy = policy or TelemetryRetentionPolicy()

    def prune_older_than(self, items: list[dict], cutoff: datetime | None = None) -> list[dict]:
        cutoff = cutoff or (datetime.now(UTC) - timedelta(days=self.policy.days_to_keep))
        return [item for item in items if self._item_timestamp(item) >= cutoff]

    def _item_timestamp(self, item: dict) -> datetime:
        timestamp = item.get("createdAtUtc") or item.get("updatedAtUtc")
        if isinstance(timestamp, datetime):
            return timestamp
        if isinstance(timestamp, str):
            return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        return datetime.now(UTC)
