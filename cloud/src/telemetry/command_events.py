from __future__ import annotations


def command_rejection_event(pool_id: str, reason_code: str, actor_id: str) -> dict:
    return {
        "event_type": "command_rejected",
        "pool_id": pool_id,
        "reason_code": reason_code,
        "actor_id": actor_id,
    }
