from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class QueueItem:
    dedupe_key: str
    payload: dict


@dataclass(frozen=True)
class GPIOMapping:
    """GPIO pin mapping for sensor/pump (for persistence)."""
    component_id: str
    pool_id: str
    gpio_pin: int
    role: str  # 'sensor' or 'actuator'
    adapter_type: str
    enabled: bool = True


class OfflineQueue:
    def __init__(self) -> None:
        self._items: deque[QueueItem] = deque()
        self._gpio_mappings: dict[str, GPIOMapping] = {}  # component_id -> mapping

    def enqueue(self, item: QueueItem) -> None:
        self._items.append(item)

    def drain(self, max_items: int = 100) -> list[QueueItem]:
        drained: list[QueueItem] = []
        for _ in range(min(max_items, len(self._items))):
            drained.append(self._items.popleft())
        return drained

    def __len__(self) -> int:
        return len(self._items)

    # GPIO Mapping Persistence (T038)

    def persist_gpio_mapping(self, mapping: GPIOMapping) -> None:
        """Save GPIO mapping to persistent store."""
        self._gpio_mappings[mapping.component_id] = mapping

    def get_gpio_mapping(self, component_id: str) -> Optional[GPIOMapping]:
        """Retrieve GPIO mapping from persistent store."""
        return self._gpio_mappings.get(component_id)

    def restore_gpio_mappings(self, pool_id: str) -> list[GPIOMapping]:
        """Restore all GPIO mappings for a pool from persistent store."""
        return [m for m in self._gpio_mappings.values() if m.pool_id == pool_id and m.enabled]

    def validate_mapping_on_restore(
        self,
        mapping: GPIOMapping,
        available_pins: set[int],
        disabled_pools: set[str],
    ) -> tuple[bool, str]:
        """
        Validate GPIO mapping before restoring after restart.
        
        Returns: (is_valid, reason_if_invalid)
        """
        # Skip if pool is disabled
        if mapping.pool_id in disabled_pools:
            return False, f"Pool {mapping.pool_id} is disabled; skipping GPIO mapping"
        
        # Validate pin is available
        if mapping.gpio_pin not in available_pins:
            return False, f"GPIO pin {mapping.gpio_pin} unavailable (in use or invalid)"
        
        # Validate pin range
        if not (0 <= mapping.gpio_pin <= 27):
            return False, f"GPIO pin {mapping.gpio_pin} out of valid range (0-27)"
        
        return True, ""
