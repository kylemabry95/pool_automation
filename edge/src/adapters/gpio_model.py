"""
GPIO adapter model and registry support for chlorine hardware binding (T035).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from adapters.base import GPIOMapping


@dataclass
class GPIOConflict:
    """Represents a GPIO pin conflict in mapping."""
    pool_id: str
    pin: int
    mapping_1: GPIOMapping
    mapping_2: GPIOMapping


class GPIORegistry:
    """Registry for GPIO pin mappings across all pools."""
    
    def __init__(self) -> None:
        self._mappings: dict[str, list[GPIOMapping]] = {}  # pool_id -> list of mappings
        self._conflicts: list[GPIOConflict] = []
    
    def register_mapping(self, mapping: GPIOMapping) -> None:
        """Register a GPIO mapping for a pool."""
        if not mapping.is_valid:
            raise ValueError(f"Invalid GPIO pin: {mapping.gpio_pin}")
        
        if mapping.pool_id not in self._mappings:
            self._mappings[mapping.pool_id] = []
        
        # Check for conflicts within this pool
        for existing in self._mappings[mapping.pool_id]:
            if existing.gpio_pin == mapping.gpio_pin and existing.enabled:
                raise ValueError(f"GPIO pin {mapping.gpio_pin} already assigned in pool {mapping.pool_id}")
        
        self._mappings[mapping.pool_id].append(mapping)
    
    def get_pool_mappings(self, pool_id: str) -> list[GPIOMapping]:
        """Get all GPIO mappings for a pool."""
        return self._mappings.get(pool_id, [])
    
    def get_mapping(self, component_id: str) -> Optional[GPIOMapping]:
        """Get GPIO mapping for a specific component."""
        for mappings in self._mappings.values():
            for mapping in mappings:
                if mapping.component_id == component_id:
                    return mapping
        return None
    
    def unregister_mapping(self, component_id: str) -> bool:
        """Remove a GPIO mapping (e.g., on component delete)."""
        for pool_mappings in self._mappings.values():
            for i, mapping in enumerate(pool_mappings):
                if mapping.component_id == component_id:
                    pool_mappings.pop(i)
                    return True
        return False
