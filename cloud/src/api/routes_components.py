from __future__ import annotations

from fastapi import APIRouter, Request
from pydantic import BaseModel

from auth.dependencies import require_pool_operate, require_pool_view


router = APIRouter(prefix="/v1/pools/{pool_id}/components", tags=["components"])
_components_by_pool: dict[str, list[dict]] = {}


class CreateComponentRequest(BaseModel):
    adapterType: str
    category: str
    displayName: str
    capabilityProfile: dict


@router.post("")
def create_component(pool_id: str, payload: CreateComponentRequest, request: Request) -> dict:
    require_pool_operate(request, pool_id)
    item = {
        "componentId": f"cmp-{len(_components_by_pool.get(pool_id, [])) + 1}",
        "category": payload.category,
        "displayName": payload.displayName,
        "operationalState": "enabled",
        "capabilityProfile": payload.capabilityProfile,
    }
    _components_by_pool.setdefault(pool_id, []).append(item)
    return item


@router.get("")
def list_components(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    return {"items": _components_by_pool.get(pool_id, [])}
