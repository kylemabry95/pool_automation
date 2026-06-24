from __future__ import annotations

from datetime import timedelta


AUDIT_RETENTION_DAYS = 365


def audit_cutoff(now) -> object:
    return now - timedelta(days=AUDIT_RETENTION_DAYS)
