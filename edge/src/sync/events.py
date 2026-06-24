from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from automation.models import ChlorineReading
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

    def emit_chlorine_reading(self, reading: ChlorineReading) -> str:
        """Emit a telemetry event for a chlorine sensor reading.
        
        Args:
            reading: The chlorine reading to emit
            
        Returns:
            Dedupe key for the event
        """
        payload = {
            "sensor_id": reading.sensor_id,
            "value": reading.value,
            "units": reading.units,
            "quality": reading.quality.value,
            "measured_at_utc": reading.measured_at_utc.isoformat(),
        }
        event = LocalTelemetryEvent(
            event_type="chlorine_reading",
            pool_id=reading.pool_id,
            payload=payload,
        )
        return self.emit(event)

    def emit_threshold_evaluation(
        self, pool_id: str, sensor_value: float | None, threshold: float, activated: bool
    ) -> str:
        """Emit a telemetry event for threshold rule evaluation.
        
        Args:
            pool_id: The pool being evaluated
            sensor_value: The sensor value evaluated
            threshold: The threshold level
            activated: Whether the pump was activated
            
        Returns:
            Dedupe key for the event
        """
        payload = {
            "sensor_value": sensor_value,
            "threshold": threshold,
            "activated": activated,
        }
        event = LocalTelemetryEvent(
            event_type="threshold_eval",
            pool_id=pool_id,
            payload=payload,
        )
        return self.emit(event)

    def emit_pump_command(
        self, pool_id: str, pump_id: str, action: str, reason: str
    ) -> str:
        """Emit a telemetry event for a pump control command.
        
        Args:
            pool_id: The pool being controlled
            pump_id: The pump component ID
            action: The command action (e.g., 'on', 'off')
            reason: The reason for the command
            
        Returns:
            Dedupe key for the event
        """
        payload = {
            "pump_id": pump_id,
            "action": action,
            "reason": reason,
        }
        event = LocalTelemetryEvent(
            event_type="pump_command",
            pool_id=pool_id,
            payload=payload,
        )
        return self.emit(event)
