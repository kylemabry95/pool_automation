from __future__ import annotations

from automation.models import AutomationRule, Component


def validate_rule_targets(rule: AutomationRule, components: list[Component]) -> None:
    target = rule.action_definition.get("component_id")
    required_capability = rule.action_definition.get("requires")
    component_map = {item.component_id: item for item in components}
    if target not in component_map:
        raise ValueError("rule targets unknown component")
    component = component_map[target]
    if not component.enabled:
        raise ValueError("rule targets disabled component")
    if required_capability and required_capability not in component.capabilities:
        raise ValueError("rule targets unsupported capability")
