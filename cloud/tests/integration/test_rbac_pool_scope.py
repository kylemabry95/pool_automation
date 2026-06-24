from __future__ import annotations

from fastapi.testclient import TestClient

from api.app import create_app


def test_pool_scope_denied_for_other_pool() -> None:
    client = TestClient(create_app())
    headers = {"x-pool-scope": "pool-a", "x-role": "viewer"}
    resp = client.get("/v1/pools/pool-b/status", headers=headers)
    assert resp.status_code == 403
