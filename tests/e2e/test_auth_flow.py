import pytest

from tests.conftest import TEST_ADMIN_EMAIL, TEST_ADMIN_PASSWORD


@pytest.mark.e2e
async def test_login_and_access_protected_route(client):
    response = await client.post(
        "/api/v1/auth/token",
        data={"username": TEST_ADMIN_EMAIL, "password": TEST_ADMIN_PASSWORD},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    protected_response = await client.get("/api/v1/categories/", headers=headers)
    assert protected_response.status_code in {200, 204, 404}
