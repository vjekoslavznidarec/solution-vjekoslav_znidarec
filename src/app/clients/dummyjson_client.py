from typing import Any

import httpx

DUMMYJSON_BASE_URL = "https://dummyjson.com"


async def fetch_todos() -> list[dict]:
    async with httpx.AsyncClient(base_url=DUMMYJSON_BASE_URL, timeout=10.0) as client:
        response = await client.get("/todos")
        response.raise_for_status()
        data = response.json()
        return data["todos"]


async def fetch_users() -> list[dict]:
    async with httpx.AsyncClient(base_url=DUMMYJSON_BASE_URL, timeout=10.0) as client:
        response = await client.get("/users", params={"limit": 0})
        response.raise_for_status()
        data = response.json()
        return data["users"]


async def login_user(
    username: str,
    password: str,
) -> dict[str, Any]:
    async with httpx.AsyncClient(
        base_url=DUMMYJSON_BASE_URL,
        timeout=10.0,
    ) as client:
        response = await client.post(
            "/auth/login",
            json={
                "username": username,
                "password": password,
                "expiresInMins": 60,
            },
        )
        response.raise_for_status()
        return response.json()


async def fetch_current_user(access_token: str) -> dict[str, Any]:
    async with httpx.AsyncClient(
        base_url=DUMMYJSON_BASE_URL,
        timeout=10.0,
    ) as client:
        response = await client.get(
            "/auth/me",
            headers={
                "Authorization": f"Bearer {access_token}",
            },
        )
        response.raise_for_status()
        return response.json()
