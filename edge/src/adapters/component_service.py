from __future__ import annotations

from adapters.component_repository import ComponentRepository
from adapters.registry import AdapterRegistry
from adapters.rollback import RollbackManager
from automation.models import Component


class ComponentService:
    def __init__(
        self,
        repository: ComponentRepository,
        registry: AdapterRegistry,
        rollback_manager: RollbackManager | None = None,
    ) -> None:
        self.repository = repository
        self.registry = registry
        self.rollback_manager = rollback_manager or RollbackManager()

    def register(self, component: Component) -> Component:
        adapter = self.registry.get(component.adapter_type)
        unsupported = component.capabilities - adapter.metadata.capabilities
        if unsupported:
            raise ValueError(f"unsupported capabilities: {sorted(unsupported)}")
        return self.repository.save(component)

    def disable(self, component_id: str) -> Component:
        component = self.repository.get(component_id)
        component.enabled = False
        return self.repository.save(component)

    def remove(self, component_id: str) -> None:
        component = self.repository.get(component_id)
        if component.enabled:
            raise ValueError("cannot remove enabled component")
        self.repository.remove(component_id)

    def register_with_rollback(self, component: Component, should_fail_init: bool = False) -> Component:
        saved = self.register(component)
        if should_fail_init:
            safe = self.rollback_manager.safe_disable(saved)
            self.repository.save(safe)
            raise RuntimeError("adapter initialization failed; component safely disabled")
        return saved
