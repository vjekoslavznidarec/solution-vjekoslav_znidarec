import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_ticket_requires_authentication(
    unauthenticated_client: AsyncClient,
) -> None:
    response = await unauthenticated_client.post(
        "/tickets",
        json={
            "title": "Protected ticket",
            "description": "This should require authentication.",
            "status": "open",
            "priority": "high",
            "assignee": "ines",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing authentication token"
