from __future__ import annotations

from datetime import UTC, datetime, timedelta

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
