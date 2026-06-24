from __future__ import annotations

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class QueueItem:
    dedupe_key: str
    payload: dict


class OfflineQueue:
    def __init__(self) -> None:
        self._items: deque[QueueItem] = deque()

    def enqueue(self, item: QueueItem) -> None:
        self._items.append(item)

    def drain(self, max_items: int = 100) -> list[QueueItem]:
        drained: list[QueueItem] = []
        for _ in range(min(max_items, len(self._items))):
            drained.append(self._items.popleft())
        return drained

    def __len__(self) -> int:
        return len(self._items)
