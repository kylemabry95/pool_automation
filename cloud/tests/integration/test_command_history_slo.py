from __future__ import annotations

import time

from fastapi.testclient import TestClient

from api.app import create_app


def test_command_submission_visible_within_slo_window() -> None:
    client = TestClient(create_app())
    headers = {"x-pool-scope": "pool-a", "x-role": "operator"}
    start = time.time()
    resp = client.post(
        "/v1/pools/pool-a/commands",
        headers=headers,
        json={"commandType": "start_pump"},
    )
    elapsed = time.time() - start
    assert resp.status_code == 200
    assert elapsed <= 10
