from __future__ import annotations

from automation.models import Component


class RollbackManager:
    def safe_disable(self, component: Component) -> Component:
        component.enabled = False
        return component
