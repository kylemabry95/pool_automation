from __future__ import annotations

from dataclasses import asdict
from uuid import uuid4

from audit.repository import AuditRecord, ImmutableAuditRepository


class AuditService:
    def __init__(self, repository: ImmutableAuditRepository) -> None:
        self.repository = repository

    def record(
        self,
        tenant_id: str,
        pool_id: str,
        actor_id: str,
        action: str,
        target_type: str,
        target_id: str,
        outcome: str,
        reason: str | None = None,
    ) -> AuditRecord:
        record = AuditRecord(
            audit_id=str(uuid4()),
            tenant_id=tenant_id,
            pool_id=pool_id,
            actor_id=actor_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            outcome=outcome,
            reason=reason,
            occurred_at_utc=self.repository.now(),
        )
        return self.repository.append(record)

    def list_pool(self, pool_id: str) -> list[dict]:
        return [asdict(item) for item in self.repository.list_for_pool(pool_id)]
