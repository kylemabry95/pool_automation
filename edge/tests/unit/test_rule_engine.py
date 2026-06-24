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
