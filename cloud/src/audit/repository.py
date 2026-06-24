from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class AuditRecord:
    audit_id: str
    tenant_id: str
    pool_id: str
    actor_id: str
    action: str
    target_type: str
    target_id: str
    outcome: str
    reason: str | None
    occurred_at_utc: datetime


class ImmutableAuditRepository:
    def __init__(self) -> None:
        self._items: list[AuditRecord] = []

    def append(self, record: AuditRecord) -> AuditRecord:
        self._items.append(record)
        return record

    def list_for_pool(self, pool_id: str) -> list[AuditRecord]:
        return [item for item in self._items if item.pool_id == pool_id]

    def list_all(self) -> list[AuditRecord]:
        return list(self._items)

    @staticmethod
    def now() -> datetime:
        return datetime.now(UTC)
