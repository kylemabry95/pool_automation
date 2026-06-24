from __future__ import annotations

from datetime import UTC, datetime

from automation.models import AutomationRule


class RuleEngine:
    def due_rules(
        self,
        rules: list[AutomationRule],
        now: datetime,
        sensor_state: dict[str, float] | None = None,
    ) -> list[AutomationRule]:
        due: list[AutomationRule] = []
        sensor_state = sensor_state or {}
        for rule in sorted((r for r in rules if r.enabled), key=lambda item: item.priority):
            if rule.trigger_type == "schedule":
                schedule_minute = int(rule.trigger_definition.get("minute", now.minute))
                if now.minute == schedule_minute:
                    due.append(rule)
            elif rule.trigger_type == "condition":
                sensor = rule.trigger_definition.get("sensor")
                op = rule.trigger_definition.get("operator", ">=")
                threshold = float(rule.trigger_definition.get("value", 0))
                current = sensor_state.get(sensor)
                if current is None:
                    continue
                if op == ">=" and current >= threshold:
                    due.append(rule)
                if op == "<=" and current <= threshold:
                    due.append(rule)
        return due

    @staticmethod
    def utc_now() -> datetime:
        return datetime.now(UTC)
