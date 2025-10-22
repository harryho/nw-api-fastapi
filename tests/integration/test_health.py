import pytest


@pytest.mark.integration
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.integration
async def test_readiness_endpoint(client):
    response = await client.get("/readiness")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"
