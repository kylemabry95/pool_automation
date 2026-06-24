from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Optional

from automation.models import PoolProfile


@dataclass
class ChlorineControlState:
    """Tracks chlorine threshold and manual override state for a pool."""
    pool_id: str
    threshold_value: float | None = None
    automatic_dosing_enabled: bool = False
    manual_override_active: bool = False
    manual_override_expires_at_utc: datetime | None = None
    updated_at_utc: datetime = field(default_factory=lambda: datetime.now(UTC))


class PoolProfileService:
    def __init__(self) -> None:
        self._profiles: dict[str, PoolProfile] = {}
        self._chlorine_control: dict[str, ChlorineControlState] = {}

    def upsert(self, profile: PoolProfile) -> PoolProfile:
        if not profile.timezone:
            raise ValueError("timezone is required")
        if not profile.name:
            raise ValueError("name is required")
        self._profiles[profile.pool_id] = profile
        return profile

    def get(self, pool_id: str) -> PoolProfile:
        if pool_id not in self._profiles:
            raise ValueError(f"pool profile not found: {pool_id}")
        return self._profiles[pool_id]

    def list_all(self) -> list[PoolProfile]:
        return list(self._profiles.values())

    # Chlorine control state management (T029)
    def upsert_chlorine_control(self, state: ChlorineControlState) -> ChlorineControlState:
        """Save or update chlorine control state for a pool."""
        state.updated_at_utc = datetime.now(UTC)
        self._chlorine_control[state.pool_id] = state
        return state

    def get_chlorine_control(self, pool_id: str) -> ChlorineControlState | None:
        """Get chlorine control state for a pool (returns None if not configured)."""
        return self._chlorine_control.get(pool_id)

    def set_automatic_dosing(self, pool_id: str, enabled: bool, threshold_value: float) -> ChlorineControlState:
        """Update automatic dosing setting and threshold (T029)."""
        state = self._chlorine_control.get(pool_id) or ChlorineControlState(pool_id=pool_id)
        state.automatic_dosing_enabled = enabled
        state.threshold_value = threshold_value
        state.updated_at_utc = datetime.now(UTC)
        self._chlorine_control[pool_id] = state
        return state

    def set_manual_override(
        self,
        pool_id: str,
        active: bool,
        expires_at_utc: datetime | None = None,
    ) -> ChlorineControlState:
        """Activate or deactivate manual override (T029)."""
        state = self._chlorine_control.get(pool_id) or ChlorineControlState(pool_id=pool_id)
        state.manual_override_active = active
        state.manual_override_expires_at_utc = expires_at_utc
        state.updated_at_utc = datetime.now(UTC)
        self._chlorine_control[pool_id] = state
        return state

    def is_manual_override_active(self, pool_id: str) -> bool:
        """Check if manual override is currently active (not expired)."""
        state = self._chlorine_control.get(pool_id)
        if not state or not state.manual_override_active:
            return False
        
        # Check if override has expired
        if state.manual_override_expires_at_utc:
            if datetime.now(UTC) > state.manual_override_expires_at_utc:
                # Override has expired - clear it
                state.manual_override_active = False
                state.updated_at_utc = datetime.now(UTC)
                return False
        
        return True
