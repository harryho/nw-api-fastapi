import asyncio
import json
import os

import httpx

API_BASE = os.getenv("SMOKE_BASE_URL", "http://localhost:8000/api/v1")
USERNAME = os.getenv("SMOKE_USERNAME", "admin@northwind.com")
PASSWORD = os.getenv("SMOKE_PASSWORD", "YourStrong@Passw0rd")


def pretty(obj):
    return json.dumps(obj, indent=2, sort_keys=True)


async def authenticate(client: httpx.AsyncClient) -> str:
    response = await client.post(
        f"{API_BASE}/auth/token",
        data={"username": USERNAME, "password": PASSWORD},
    )
    response.raise_for_status()
    token = response.json()["access_token"]
    return token


async def run() -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        token = await authenticate(client)
        headers = {"Authorization": f"Bearer {token}"}

        categories = await client.get(f"{API_BASE}/categories", headers=headers)
        categories.raise_for_status()
        print("Categories:")
        print(pretty(categories.json()))

        suppliers = await client.get(f"{API_BASE}/suppliers", headers=headers)
        suppliers.raise_for_status()
        print("Suppliers:")
        print(pretty(suppliers.json()))

        products = await client.get(f"{API_BASE}/products", headers=headers)
        products.raise_for_status()
        print("Products:")
        print(pretty(products.json()))


if __name__ == "__main__":
    asyncio.run(run())
