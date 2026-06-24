from __future__ import annotations

from fastapi.testclient import TestClient

from api.app import create_app


def test_put_and_get_pool_profile_contract_shape() -> None:
    client = TestClient(create_app())
    payload = {
        "pool_id": "pool-1",
        "tenant_id": "tenant-1",
        "name": "Pool One",
        "timezone": "America/Phoenix",
        "policies": {"max_temp": 95},
    }
    put_resp = client.put("/v1/pool-profiles/pool-1", json=payload)
    assert put_resp.status_code == 200
    assert put_resp.json()["timezone"] == "America/Phoenix"

    get_resp = client.get("/v1/pool-profiles/pool-1")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert set(body.keys()) >= {"pool_id", "tenant_id", "name", "timezone", "policies"}
