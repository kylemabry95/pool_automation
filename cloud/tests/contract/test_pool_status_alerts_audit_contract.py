from __future__ import annotations

from fastapi.testclient import TestClient

from api.app import create_app


def test_status_alerts_audit_contract_shapes() -> None:
    client = TestClient(create_app())
    headers = {"x-pool-scope": "pool-a", "x-role": "viewer"}
    status = client.get("/v1/pools/pool-a/status", headers=headers)
    assert status.status_code == 200
    assert set(status.json().keys()) >= {"poolId", "online", "components", "updatedAtUtc"}

    alerts = client.get("/v1/pools/pool-a/alerts", headers=headers)
    assert alerts.status_code == 200
    assert "items" in alerts.json()

    audit = client.get("/v1/pools/pool-a/audit", headers=headers)
    assert audit.status_code == 200
    assert "items" in audit.json()
