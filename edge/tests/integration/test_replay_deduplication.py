from __future__ import annotations

from sync.queue import OfflineQueue, QueueItem
from sync.replay import ReplayService


def test_replay_deduplicates_by_key() -> None:
    queue = OfflineQueue()
    queue.enqueue(QueueItem(dedupe_key="k1", payload={"v": 1}))
    queue.enqueue(QueueItem(dedupe_key="k1", payload={"v": 2}))
    replay = ReplayService(queue)
    delivered = replay.replay()
    assert delivered == [{"v": 1}]
