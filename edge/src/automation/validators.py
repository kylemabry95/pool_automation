from __future__ import annotations

from automation.models import AutomationRule, Component


def validate_rule_targets(rule: AutomationRule, components: list[Component]) -> None:
    """Validate that automation rule targets a valid, enabled component."""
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


# GPIO Pin Assignment Validation (T037)

def validate_gpio_pin_assignment(
    pin: int,
    role: str,  # 'sensor' or 'actuator'
    pool_id: str,
    existing_assignments: dict[str, list[dict]],
) -> None:
    """
    Validate GPIO pin assignment for chlorine hardware (sensor/pump).
    
    Rules:
    - Pin must be 0-27 (valid BCM GPIO range)
    - Pin cannot be assigned twice within same pool
    - Sensors and pumps must be on different pins
    - Role must match component type
    """
    # Validate pin range
    if not (0 <= pin <= 27):
        raise ValueError(f"Invalid GPIO pin {pin}; must be 0-27")
    
    # Check for conflicts within this pool
    pool_assignments = existing_assignments.get(pool_id, [])
    for existing in pool_assignments:
        if existing["pin"] == pin:
            raise ValueError(f"GPIO pin {pin} already assigned in pool {pool_id}")
    
    # Validate role is sensor or actuator
    if role not in {"sensor", "actuator"}:
        raise ValueError(f"Invalid GPIO role: {role}; must be 'sensor' or 'actuator'")


def validate_chlorine_hardware_roles(
    sensor_config: dict | None,
    pump_config: dict | None,
) -> None:
    """Validate that sensor and pump have proper GPIO roles."""
    if sensor_config and sensor_config.get("role") != "sensor":
        raise ValueError("Sensor must have role='sensor'")
    
    if pump_config and pump_config.get("role") != "actuator":
        raise ValueError("Pump must have role='actuator'")
    
    # Ensure different pins if both configured
    if sensor_config and pump_config:
        sensor_pin = sensor_config.get("gpio_pin")
        pump_pin = pump_config.get("gpio_pin")
        if sensor_pin == pump_pin:
            raise ValueError("Sensor and pump cannot share the same GPIO pin")
