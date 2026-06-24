from __future__ import annotations

import hashlib
import json


def make_dedupe_key(pool_id: str, event_type: str, payload: dict) -> str:
    raw = json.dumps({"pool_id": pool_id, "event_type": event_type, "payload": payload}, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
