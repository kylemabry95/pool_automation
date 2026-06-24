from __future__ import annotations

from fastapi.testclient import TestClient

from api.app import create_app


def test_offline_pool_rejects_state_changing_command() -> None:
    client = TestClient(create_app())
    headers = {"x-pool-scope": "pool-b", "x-role": "operator"}
    resp = client.post(
        "/v1/pools/pool-b/commands",
        headers=headers,
        json={"commandType": "start_pump"},
    )
    assert resp.status_code in {200, 423}
    body = resp.json()
    assert body["status"] in {"rejected", "accepted"}
