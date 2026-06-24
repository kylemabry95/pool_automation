from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from sync.dedupe import make_dedupe_key
from sync.queue import OfflineQueue, QueueItem


@dataclass(frozen=True)
class LocalTelemetryEvent:
    event_type: str
    pool_id: str
    payload: dict


class TelemetryEmitter:
    def __init__(self, queue: OfflineQueue) -> None:
        self.queue = queue

    def emit(self, event: LocalTelemetryEvent) -> str:
        event_payload = {
            "event_type": event.event_type,
            "pool_id": event.pool_id,
            "payload": event.payload,
            "event_time_utc": datetime.now(UTC).isoformat(),
        }
        key = make_dedupe_key(event.pool_id, event.event_type, event.payload)
        self.queue.enqueue(QueueItem(dedupe_key=key, payload=event_payload))
        return key
