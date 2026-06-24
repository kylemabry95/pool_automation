from __future__ import annotations

import pytest

from automation.models import PoolProfile
from automation.pool_profile_service import PoolProfileService


def test_create_pool_profile() -> None:
    svc = PoolProfileService()
    profile = svc.upsert(PoolProfile(pool_id="p1", name="Backyard", timezone="America/New_York"))
    assert profile.pool_id == "p1"


def test_reject_invalid_timezone() -> None:
    svc = PoolProfileService()
    with pytest.raises(ValueError):
        svc.upsert(PoolProfile(pool_id="p1", name="Backyard", timezone=""))
