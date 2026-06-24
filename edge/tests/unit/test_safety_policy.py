from __future__ import annotations

from datetime import UTC, datetime, timedelta

from automation.models import ChlorineReading, ReadingQuality
from safety.policy import SafetyPolicyEvaluator


def test_blocks_heater_when_sensor_stale() -> None:
    policy = SafetyPolicyEvaluator(stale_sensor_seconds=10)
    stale = datetime.now(UTC) - timedelta(seconds=30)
    decision = policy.evaluate("set_heater", stale)
    assert decision.approved is False
    assert decision.reason == "stale_sensor"


def test_blocks_when_sensor_missing() -> None:
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("set_heater", None)
    assert decision.approved is False
    assert decision.reason == "missing_sensor"


def test_allows_non_actuator_command_without_sensor() -> None:
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("read_status", None)
    assert decision.approved is True


# Chlorine Safety Tests (US2 - SC-003)


def test_blocks_chlorine_pump_when_reading_stale() -> None:
    """Test that stale chlorine readings block pump activation (SC-003)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    stale_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=0.5,
        units="ppm",
        measured_at_utc=now - timedelta(seconds=360),  # 6 minutes ago (stale)
        ingested_at_utc=now,
        quality=ReadingQuality.STALE,
    )
    
    assert stale_reading.is_safe_for_dosing() is False
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("activate_chlorine_pump", reading=stale_reading)
    assert decision.approved is False


def test_blocks_chlorine_pump_when_reading_invalid() -> None:
    """Test that invalid chlorine readings block pump activation (SC-003)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    invalid_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=None,
        units="ppm",
        measured_at_utc=now,
        ingested_at_utc=now,
        quality=ReadingQuality.INVALID,
    )
    
    assert invalid_reading.is_safe_for_dosing() is False
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("activate_chlorine_pump", reading=invalid_reading)
    assert decision.approved is False


def test_blocks_chlorine_pump_when_reading_missing() -> None:
    """Test that missing chlorine readings block pump activation (SC-003)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    missing_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=None,
        units="ppm",
        measured_at_utc=now,
        ingested_at_utc=now,
        quality=ReadingQuality.MISSING,
    )
    
    assert missing_reading.is_safe_for_dosing() is False
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("activate_chlorine_pump", reading=missing_reading)
    assert decision.approved is False


def test_allows_chlorine_pump_when_reading_valid() -> None:
    """Test that valid chlorine readings allow pump activation (safety gate passes)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    valid_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=0.8,  # Below threshold
        units="ppm",
        measured_at_utc=now,
        ingested_at_utc=now,
        quality=ReadingQuality.VALID,
    )
    
    assert valid_reading.is_safe_for_dosing() is True
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("activate_chlorine_pump", reading=valid_reading)
    assert decision.approved is True


def test_blocks_chlorine_pump_when_sensor_disconnected() -> None:
    """Test that disconnected sensor blocks pump activation (SC-003)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=None,
        units="ppm",
        measured_at_utc=now,
        ingested_at_utc=now,
        quality=ReadingQuality.MISSING,  # No reading when disconnected
    )
    
    assert reading.is_safe_for_dosing() is False
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("activate_chlorine_pump", reading=reading)
    assert decision.approved is False


def test_manual_override_respects_safety_policy() -> None:
    """Test that manual override pump activation also respects safety policy (stale readings block it)."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    stale_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=2.0,
        units="ppm",
        measured_at_utc=now - timedelta(seconds=600),  # Stale
        ingested_at_utc=now,
        quality=ReadingQuality.STALE,
    )
    
    # Manual override should still be blocked if reading is unsafe
    assert stale_reading.is_safe_for_dosing() is False
    policy = SafetyPolicyEvaluator()
    decision = policy.evaluate("manual_override_chlorine_pump", reading=stale_reading)
    assert decision.approved is False
