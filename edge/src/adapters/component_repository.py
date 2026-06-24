from __future__ import annotations

from automation.models import Component


class ComponentRepository:
    def __init__(self) -> None:
        self._items: dict[str, Component] = {}

    def save(self, component: Component) -> Component:
        self._items[component.component_id] = component
        return component

    def get(self, component_id: str) -> Component:
        if component_id not in self._items:
            raise ValueError(f"component not found: {component_id}")
        return self._items[component_id]

    def list_for_pool(self, pool_id: str) -> list[Component]:
        return [item for item in self._items.values() if item.pool_id == pool_id]

    def remove(self, component_id: str) -> None:
        self._items.pop(component_id, None)
