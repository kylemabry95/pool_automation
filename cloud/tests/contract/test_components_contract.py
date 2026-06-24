from __future__ import annotations

from fastapi.testclient import TestClient

from api.app import create_app


def test_component_registration_and_list_contract() -> None:
    client = TestClient(create_app())
    headers = {"x-pool-scope": "pool-a", "x-role": "operator"}
    create = client.post(
        "/v1/pools/pool-a/components",
        headers=headers,
        json={
            "adapterType": "heater-sim",
            "category": "heater",
            "displayName": "Heater",
            "capabilityProfile": {"set_temp": True},
        },
    )
    assert create.status_code == 200
    body = create.json()
    assert set(body.keys()) >= {"componentId", "category", "displayName", "operationalState"}

    listing = client.get("/v1/pools/pool-a/components", headers=headers)
    assert listing.status_code == 200
    assert isinstance(listing.json().get("items"), list)
