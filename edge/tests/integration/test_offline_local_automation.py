from __future__ import annotations

from datetime import UTC, datetime

from automation.models import AutomationRule
from automation.rule_engine import RuleEngine
from sync.queue import OfflineQueue
from sync.events import LocalTelemetryEvent, TelemetryEmitter


def test_offline_rule_execution_buffers_telemetry() -> None:
    engine = RuleEngine()
    queue = OfflineQueue()
    emitter = TelemetryEmitter(queue)
    now = datetime(2026, 1, 1, 10, 15, tzinfo=UTC)
    rule = AutomationRule(
        rule_id="rule-offline",
        pool_id="pool-1",
        name="offline pump schedule",
        trigger_type="schedule",
        trigger_definition={"minute": 15},
        action_definition={"command_type": "start_pump"},
    )

    due = engine.due_rules([rule], now=now)
    assert len(due) == 1

    key = emitter.emit(
        LocalTelemetryEvent(
            event_type="command_applied",
            pool_id="pool-1",
            payload={"rule_id": due[0].rule_id, "offline": True},
        )
    )
    assert key
    assert len(queue) == 1
