from __future__ import annotations

from datetime import UTC, datetime
from fastapi import APIRouter
from pydantic import BaseModel

from automation.models import PoolProfile, ChlorineReading, ReadingQuality, SensorStatus
from automation.pool_profile_service import PoolProfileService


router = APIRouter(prefix="/local", tags=["local-control"])
_service = PoolProfileService()

# Mock chlorine reading storage (in production: query from local SQLite database)
_chlorine_readings = {
    "pool-a": ChlorineReading(
        reading_id="reading-001",
        pool_id="pool-a",
        sensor_id="sensor-chlorine-01",
        value=1.5,
        units="ppm",
        measured_at_utc=datetime.now(UTC),
        ingested_at_utc=datetime.now(UTC),
        quality=ReadingQuality.VALID,
    )
}


class PoolProfileInput(BaseModel):
    pool_id: str
    name: str
    timezone: str
    policies: dict = {}


class ChlorineStatusOutput(BaseModel):
    pool_id: str
    chlorineLevel: float | None
    units: str
    sensorStatus: str
    readingQuality: str
    measuredAtUtc: str | None
    updatedAtUtc: str


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/status")
def status() -> dict[str, str]:
    return {"controller": "online"}


@router.get("/pools/{pool_id}/chlorine")
def get_chlorine_status(pool_id: str) -> ChlorineStatusOutput:
    """Get the current chlorine reading for a pool.
    
    Returns the latest chlorine sensor reading with quality metadata for safety evaluation.
    """
    reading = _chlorine_readings.get(pool_id)
    
    if reading is None:
        # Sensor not configured or no reading available
        return ChlorineStatusOutput(
            pool_id=pool_id,
            chlorineLevel=None,
            units="ppm",
            sensorStatus=SensorStatus.UNKNOWN.value,
            readingQuality=ReadingQuality.MISSING.value,
            measuredAtUtc=None,
            updatedAtUtc=datetime.now(UTC).isoformat(),
        )
    
    return ChlorineStatusOutput(
        pool_id=pool_id,
        chlorineLevel=reading.value,
        units=reading.units,
        sensorStatus=SensorStatus.ACTIVE.value if reading.quality == ReadingQuality.VALID else SensorStatus.STALE.value,
        readingQuality=reading.quality.value,
        measuredAtUtc=reading.measured_at_utc.isoformat(),
        updatedAtUtc=datetime.now(UTC).isoformat(),
    )


@router.post("/manual-override")
def manual_override(payload: dict) -> dict:
    return {"accepted": True, "request": payload}


@router.post("/pool-profiles")
def create_or_update_pool_profile(payload: PoolProfileInput) -> dict:
    profile = _service.upsert(PoolProfile(**payload.model_dump()))
    return {"pool_id": profile.pool_id, "name": profile.name, "timezone": profile.timezone}
