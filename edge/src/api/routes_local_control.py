from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from automation.models import PoolProfile
from automation.pool_profile_service import PoolProfileService


router = APIRouter(prefix="/local", tags=["local-control"])
_service = PoolProfileService()


class PoolProfileInput(BaseModel):
    pool_id: str
    name: str
    timezone: str
    policies: dict = {}


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/status")
def status() -> dict[str, str]:
    return {"controller": "online"}


@router.post("/manual-override")
def manual_override(payload: dict) -> dict:
    return {"accepted": True, "request": payload}


@router.post("/pool-profiles")
def create_or_update_pool_profile(payload: PoolProfileInput) -> dict:
    profile = _service.upsert(PoolProfile(**payload.model_dump()))
    return {"pool_id": profile.pool_id, "name": profile.name, "timezone": profile.timezone}
