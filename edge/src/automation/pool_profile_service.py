from __future__ import annotations

from automation.models import PoolProfile


class PoolProfileService:
    def __init__(self) -> None:
        self._profiles: dict[str, PoolProfile] = {}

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
