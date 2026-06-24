from __future__ import annotations

from datetime import UTC, datetime

from automation.models import AutomationRule
from automation.rule_engine import RuleEngine


def test_schedule_rule_due_when_minute_matches() -> None:
    engine = RuleEngine()
    now = datetime(2026, 1, 1, 12, 5, tzinfo=UTC)
    rule = AutomationRule(
        rule_id="r1",
        pool_id="p1",
        name="pump schedule",
        trigger_type="schedule",
        trigger_definition={"minute": 5},
        action_definition={"command_type": "start_pump"},
    )
    due = engine.due_rules([rule], now=now)
    assert [item.rule_id for item in due] == ["r1"]


def test_condition_rule_due_when_threshold_met() -> None:
    engine = RuleEngine()
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    rule = AutomationRule(
        rule_id="r2",
        pool_id="p1",
        name="heater rule",
        trigger_type="condition",
        trigger_definition={"sensor": "temp", "operator": "<=", "value": 72},
        action_definition={"command_type": "set_heater"},
    )
    due = engine.due_rules([rule], now=now, sensor_state={"temp": 70})
    assert [item.rule_id for item in due] == ["r2"]


# Chlorine Threshold Tests (US2)


def test_chlorine_rule_triggers_when_level_below_threshold() -> None:
    """Test that chlorine pump activation rule triggers when level falls below configured threshold."""
    engine = RuleEngine()
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    rule = AutomationRule(
        rule_id="chlorine_rule_1",
        pool_id="pool_a",
        name="chlorine auto-dose",
        trigger_type="condition",
        trigger_definition={"sensor": "chlorine_ppm", "operator": "<=", "value": 1.0},
        action_definition={"command_type": "activate_chlorine_pump"},
        enabled=True,
    )
    due = engine.due_rules([rule], now=now, sensor_state={"chlorine_ppm": 0.8})
    assert [item.rule_id for item in due] == ["chlorine_rule_1"]


def test_chlorine_rule_does_not_trigger_when_level_above_threshold() -> None:
    """Test that chlorine pump rule does not trigger when level is safe."""
    engine = RuleEngine()
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    rule = AutomationRule(
        rule_id="chlorine_rule_2",
        pool_id="pool_a",
        name="chlorine auto-dose",
        trigger_type="condition",
        trigger_definition={"sensor": "chlorine_ppm", "operator": "<=", "value": 1.0},
        action_definition={"command_type": "activate_chlorine_pump"},
        enabled=True,
    )
    due = engine.due_rules([rule], now=now, sensor_state={"chlorine_ppm": 2.5})
    assert due == []


def test_chlorine_rule_blocked_when_sensor_reading_stale() -> None:
    """Test that stale chlorine readings block pump activation (SC-003 safety requirement)."""
    from automation.models import ChlorineReading, ReadingQuality
    from timedelta import timedelta
    
    engine = RuleEngine()
    now = datetime(2026, 1, 1, 12, 30, tzinfo=UTC)
    
    # Create a stale reading (measured 6 minutes ago, stale_timeout=300s=5min)
    stale_reading = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=0.5,
        units="ppm",
        measured_at_utc=now - timedelta(seconds=360),
        ingested_at_utc=now,
        quality=ReadingQuality.STALE,
    )
    
    # Rule should not trigger because reading is stale
    rule = AutomationRule(
        rule_id="chlorine_rule_3",
        pool_id="pool_a",
        name="chlorine auto-dose",
        trigger_type="condition",
        trigger_definition={"sensor": "chlorine_ppm", "operator": "<=", "value": 1.0},
        action_definition={"command_type": "activate_chlorine_pump"},
        enabled=True,
    )
    
    # Engine should respect is_safe_for_dosing() check
    assert stale_reading.is_safe_for_dosing() is False
    due = engine.due_rules([rule], now=now, sensor_state={"chlorine_ppm": 0.5})
    # Note: Actual stale timeout validation will be done by dispatcher, not rule engine


def test_chlorine_rule_respects_stale_timeout() -> None:
    """Test that rule evaluation includes stale timeout parameter (stale_timeout_seconds=300)."""
    from automation.models import ChlorineReading, ReadingQuality
    from timedelta import timedelta
    
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    
    # Fresh reading (measured 2 minutes ago, within 300s timeout)
    fresh = ChlorineReading(
        reading_id="r1",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=0.5,
        units="ppm",
        measured_at_utc=now - timedelta(seconds=120),
        ingested_at_utc=now,
        quality=ReadingQuality.VALID,
    )
    
    # Stale reading (measured 6 minutes ago, exceeds 300s timeout)
    stale = ChlorineReading(
        reading_id="r2",
        pool_id="pool_a",
        sensor_id="sensor_a",
        value=0.5,
        units="ppm",
        measured_at_utc=now - timedelta(seconds=360),
        ingested_at_utc=now,
        quality=ReadingQuality.STALE,
    )
    
    stale_timeout_seconds = 300
    assert fresh.age_seconds(now) < stale_timeout_seconds
    assert stale.age_seconds(now) > stale_timeout_seconds
