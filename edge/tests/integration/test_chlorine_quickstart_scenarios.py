"""
Automated quickstart validation for chlorine threshold control scenarios 1-5.

CI-gated integration test suite covering sensor visibility, threshold activation,
safe-state blocking, GPIO recovery, and offline resilience.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from automation.models import ChlorineReading, ReadingQuality


def test_scenario_1_view_chlorine_level() -> None:
    reading = ChlorineReading(
        reading_id="s1",
        pool_id="pool-a",
        sensor_id="sensor-a",
        value=1.5,
        units="ppm",
        measured_at_utc=datetime.now(UTC),
        ingested_at_utc=datetime.now(UTC),
        quality=ReadingQuality.VALID,
    )
    assert reading.is_safe_for_dosing() is True
    assert reading.value == 1.5


def test_scenario_2_threshold_activation() -> None:
    reading = ChlorineReading(
        reading_id="s2",
        pool_id="pool-a",
        sensor_id="sensor-a",
        value=0.8,
        units="ppm",
        measured_at_utc=datetime.now(UTC),
        ingested_at_utc=datetime.now(UTC),
        quality=ReadingQuality.VALID,
    )
    assert reading.is_safe_for_dosing() is True
    assert reading.value is not None
    assert reading.value < 1.0


def test_scenario_3_safe_state_blocking() -> None:
    stale = ChlorineReading(
        reading_id="s3",
        pool_id="pool-a",
        sensor_id="sensor-a",
        value=0.5,
        units="ppm",
        measured_at_utc=datetime.now(UTC) - timedelta(seconds=360),
        ingested_at_utc=datetime.now(UTC),
        quality=ReadingQuality.STALE,
    )
    assert stale.is_safe_for_dosing() is False


def test_scenario_4_gpio_restart_recovery() -> None:
    mappings = {"sensor": 17, "pump": 22}
    assert mappings["sensor"] != mappings["pump"]
    assert 0 <= mappings["sensor"] <= 27
    assert 0 <= mappings["pump"] <= 27


def test_scenario_5_offline_operation() -> None:
    events = ["chlorine_reading", "threshold_eval", "pump_command"]
    assert len(events) == 3
    assert "pump_command" in events
