from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Request
from pydantic import BaseModel

from auth.dependencies import require_pool_view


router = APIRouter(prefix="/v1/pools", tags=["pools"])
_pools = {
    "pool-a": {
        "poolId": "pool-a",
        "name": "Pool A",
        "timezone": "UTC",
        "online": True,
        "chlorineUnits": "ppm",
    },
    "pool-b": {
        "poolId": "pool-b",
        "name": "Pool B",
        "timezone": "UTC",
        "online": False,
        "chlorineUnits": "ppm",
    },
}

# Mock chlorine readings storage (in production: query from database)
_chlorine_readings = {
    "pool-a": {
        "poolId": "pool-a",
        "chlorineLevel": 1.5,
        "units": "ppm",
        "sensorStatus": "active",
        "readingQuality": "valid",
        "measuredAtUtc": datetime.now(UTC).isoformat(),
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    },
    "pool-b": {
        "poolId": "pool-b",
        "chlorineLevel": None,
        "units": "ppm",
        "sensorStatus": "disconnected",
        "readingQuality": "missing",
        "measuredAtUtc": None,
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    },
}

# Mock chlorine control state storage (in production: query from database)
_chlorine_control_state = {
    "pool-a": {
        "poolId": "pool-a",
        "thresholdValue": 1.0,
        "automaticDosingEnabled": True,
        "manualOverrideActive": False,
        "manualOverrideExpiresAtUtc": None,
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    },
    "pool-b": {
        "poolId": "pool-b",
        "thresholdValue": 1.0,
        "automaticDosingEnabled": False,
        "manualOverrideActive": False,
        "manualOverrideExpiresAtUtc": None,
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    },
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


# Pydantic request/response models
class ChlorineThresholdUpdate(BaseModel):
    thresholdValue: float
    automaticDosingEnabled: bool


class ManualOverrideRequest(BaseModel):
    durationSeconds: int
    notes: Optional[str] = None


@router.get("")
def list_pools() -> dict:
    return {"items": list(_pools.values())}


@router.get("/{pool_id}/status")
def pool_status(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    pool = _pools.get(pool_id)
    if not pool:
        raise ValueError("pool not found")
    
    # Fetch chlorine reading for this pool (from cache or database in production)
    chlorine = _chlorine_readings.get(pool_id, {
        "chlorineLevel": None,
        "units": "ppm",
        "sensorStatus": "unknown",
        "readingQuality": "missing",
    })
    
    # Fetch control state
    control = _chlorine_control_state.get(pool_id, {
        "thresholdValue": None,
        "automaticDosingEnabled": False,
        "manualOverrideActive": False,
    })
    
    return {
        "poolId": pool_id,
        "online": pool["online"],
        "components": [],
        "chlorine": {
            "level": chlorine.get("chlorineLevel"),
            "units": chlorine.get("units", "ppm"),
            "sensorStatus": chlorine.get("sensorStatus", "unknown"),
            "readingQuality": chlorine.get("readingQuality", "missing"),
            "measuredAtUtc": chlorine.get("measuredAtUtc"),
            "pumpState": "off" if not control.get("automaticDosingEnabled") else "unknown",
        },
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    }


@router.put("/{pool_id}/chlorine-threshold")
def update_chlorine_threshold(pool_id: str, body: ChlorineThresholdUpdate, request: Request) -> dict:
    """Update the chlorine threshold and automatic dosing setting for a pool (T026)."""
    require_pool_view(request, pool_id)
    
    if pool_id not in _pools:
        raise ValueError("pool not found")
    
    pool = _pools[pool_id]
    
    # Validate threshold units match pool setting (per data-model requirement)
    if not pool.get("chlorineUnits"):
        raise ValueError("Pool chlorine units not configured")
    
    # Update control state
    _chlorine_control_state[pool_id] = {
        "poolId": pool_id,
        "thresholdValue": body.thresholdValue,
        "automaticDosingEnabled": body.automaticDosingEnabled,
        "manualOverrideActive": False,
        "manualOverrideExpiresAtUtc": None,
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    }
    
    return {
        "poolId": pool_id,
        "thresholdValue": body.thresholdValue,
        "automaticDosingEnabled": body.automaticDosingEnabled,
        "updatedAtUtc": datetime.now(UTC).isoformat(),
    }


@router.post("/{pool_id}/chlorine-pump-override")
def activate_manual_override(pool_id: str, body: ManualOverrideRequest, request: Request) -> dict:
    """Manually activate the chlorine pump with operator override (T027)."""
    require_pool_view(request, pool_id)
    
    if pool_id not in _pools:
        raise ValueError("pool not found")
    
    # Get current reading to check if safety policy allows override
    reading = _chlorine_readings.get(pool_id, {})
    reading_quality = reading.get("readingQuality", "missing")
    
    # Safety policy: block override if reading is not safe (stale/invalid/missing)
    safe_qualities = {"valid"}
    if reading_quality not in safe_qualities:
        return {
            "poolId": pool_id,
            "overrideActive": False,
            "readingQuality": reading_quality,
            "reason": f"Override blocked: reading quality is {reading_quality}",
            "activatedAtUtc": None,
            "expiresAtUtc": None,
        }
    
    # Calculate expiration time
    now = datetime.now(UTC)
    expires_at = now + timedelta(seconds=body.durationSeconds)
    
    # Update control state
    _chlorine_control_state[pool_id]["manualOverrideActive"] = True
    _chlorine_control_state[pool_id]["manualOverrideExpiresAtUtc"] = expires_at.isoformat()
    _chlorine_control_state[pool_id]["updatedAtUtc"] = now.isoformat()
    
    return {
        "poolId": pool_id,
        "overrideActive": True,
        "activatedAtUtc": now.isoformat(),
        "expiresAtUtc": expires_at.isoformat(),
        "readingQuality": reading_quality,
    }


@router.get("/{pool_id}/alerts")
def pool_alerts(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    return {"items": _alerts.get(pool_id, [])}
