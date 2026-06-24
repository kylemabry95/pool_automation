from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PoolProfile:
    pool_id: str
    name: str
    timezone: str
    policies: dict = field(default_factory=dict)


@dataclass
class Component:
    component_id: str
    pool_id: str
    adapter_type: str
    category: str
    display_name: str
    enabled: bool = True
    capabilities: set[str] = field(default_factory=set)


@dataclass
class AutomationRule:
    rule_id: str
    pool_id: str
    name: str
    trigger_type: str
    trigger_definition: dict
    action_definition: dict
    enabled: bool = True
    priority: int = 100
