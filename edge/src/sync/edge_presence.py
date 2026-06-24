from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass
class EdgePresence:
    pool_id: str
    online: bool
    updated_at_utc: datetime


class EdgePresenceService:
    def __init__(self) -> None:
        self._state: dict[str, EdgePresence] = {}

    def update(self, pool_id: str, online: bool) -> EdgePresence:
        presence = EdgePresence(pool_id=pool_id, online=online, updated_at_utc=datetime.now(UTC))
        self._state[pool_id] = presence
        return presence

    def get(self, pool_id: str) -> EdgePresence:
        return self._state.get(pool_id, EdgePresence(pool_id=pool_id, online=False, updated_at_utc=datetime.now(UTC)))
