from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Request

from auth.dependencies import require_pool_view


router = APIRouter(prefix="/v1/pools", tags=["pools"])
_pools = {
    "pool-a": {"poolId": "pool-a", "name": "Pool A", "timezone": "UTC", "online": True},
    "pool-b": {"poolId": "pool-b", "name": "Pool B", "timezone": "UTC", "online": False},
}
_alerts = {
    "pool-a": [
        {
            "alertId": "alert-1",
            "severity": "warning",
            "category": "connectivity",
            "message": "Intermittent link",
            "status": "open",
            "createdAtUtc": datetime.now(UTC).isoformat(),
        }
    ]
}


@router.get("")
def list_pools() -> dict:
    return {"items": list(_pools.values())}


@router.get("/{pool_id}/status")
def pool_status(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    pool = _pools.get(pool_id)
    if not pool:
        raise ValueError("pool not found")
    return {
        "poolId": pool_id,
        "online": pool["online"],
        "components": [],
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    }


@router.get("/{pool_id}/alerts")
def pool_alerts(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    return {"items": _alerts.get(pool_id, [])}
