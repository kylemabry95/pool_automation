from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(prefix="/v1/pool-profiles", tags=["pool-profiles"])


class PoolProfilePayload(BaseModel):
    pool_id: str
    tenant_id: str
    name: str
    timezone: str
    policies: dict = {}


_profiles: dict[str, dict] = {}


@router.put("/{pool_id}")
def upsert_pool_profile(pool_id: str, payload: PoolProfilePayload) -> dict:
    if payload.pool_id != pool_id:
        raise ValueError("pool_id mismatch")
    _profiles[pool_id] = payload.model_dump()
    return _profiles[pool_id]


@router.get("/{pool_id}")
def get_pool_profile(pool_id: str) -> dict:
    if pool_id not in _profiles:
        raise ValueError("pool not found")
    return _profiles[pool_id]
