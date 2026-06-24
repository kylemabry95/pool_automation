from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from audit.service import AuditService
from auth.dependencies import require_pool_operate
from audit.repository import ImmutableAuditRepository
from telemetry.command_events import command_rejection_event


router = APIRouter(prefix="/v1/pools/{pool_id}/commands", tags=["commands"])
_presence: dict[str, bool] = {"pool-a": True, "pool-b": False}
_audit = AuditService(ImmutableAuditRepository())
_events: list[dict] = []


class HostedCommandRequest(BaseModel):
    componentId: str | None = None
    commandType: str
    parameters: dict = {}


@router.post("")
def submit_command(pool_id: str, payload: HostedCommandRequest, request: Request):
    actor = require_pool_operate(request, pool_id)
    if not _presence.get(pool_id, False):
        _audit.record(
            tenant_id=actor.tenant_id,
            pool_id=pool_id,
            actor_id=actor.operator_id,
            action="submit_command",
            target_type="pool",
            target_id=pool_id,
            outcome="blocked",
            reason="edge_offline",
        )
        _events.append(command_rejection_event(pool_id, "edge_offline", actor.operator_id))
        return JSONResponse(
            status_code=423,
            content={
                "status": "rejected",
                "reasonCode": "edge_offline",
                "message": "Edge offline, command rejected",
            },
        )
    _audit.record(
        tenant_id=actor.tenant_id,
        pool_id=pool_id,
        actor_id=actor.operator_id,
        action="submit_command",
        target_type="component" if payload.componentId else "pool",
        target_id=payload.componentId or pool_id,
        outcome="success",
    )
    return {"commandId": str(uuid4()), "status": "accepted"}
