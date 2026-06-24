from __future__ import annotations

from fastapi import APIRouter, Request

from audit.repository import ImmutableAuditRepository
from audit.service import AuditService
from auth.dependencies import require_pool_view


router = APIRouter(prefix="/v1/pools/{pool_id}/audit", tags=["audit"])
_repo = ImmutableAuditRepository()
_service = AuditService(_repo)


@router.get("")
def list_audit(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    return {"items": _service.list_pool(pool_id)}
