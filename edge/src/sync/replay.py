from __future__ import annotations

from sync.queue import OfflineQueue, QueueItem


class ReplayService:
    def __init__(self, queue: OfflineQueue) -> None:
        self.queue = queue
        self._seen_keys: set[str] = set()

    def replay(self, max_items: int = 100) -> list[dict]:
        delivered: list[dict] = []
        for item in self.queue.drain(max_items=max_items):
            if item.dedupe_key in self._seen_keys:
                continue
            self._seen_keys.add(item.dedupe_key)
            delivered.append(item.payload)
        return delivered

    def queue_item(self, item: QueueItem) -> None:
        self.queue.enqueue(item)
