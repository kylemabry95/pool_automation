from __future__ import annotations

from automation.models import Component


def component_to_sync_payload(component: Component) -> dict:
    return {
        "componentId": component.component_id,
        "poolId": component.pool_id,
        "category": component.category,
        "displayName": component.display_name,
        "enabled": component.enabled,
        "capabilityProfile": sorted(component.capabilities),
    }
