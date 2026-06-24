from __future__ import annotations

from datetime import timedelta


TELEMETRY_RETENTION_DAYS = 365


def telemetry_cutoff(now) -> object:
    return now - timedelta(days=TELEMETRY_RETENTION_DAYS)
