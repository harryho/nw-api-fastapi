import pytest


@pytest.mark.integration
async def test_list_categories_requires_auth(client):
    response = await client.get("/api/v1/categories/")
    assert response.status_code in {401, 403}
