import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_ticket_stats(client: AsyncClient) -> None:
    await client.post(
        "/tickets",
        json={
            "title": "First ticket",
            "description": "First test ticket",
            "status": "open",
            "priority": "high",
            "assignee": "ines",
        },
    )

    await client.post(
        "/tickets",
        json={
            "title": "Second ticket",
            "description": "Second test ticket",
            "status": "closed",
            "priority": "low",
            "assignee": "marko",
        },
    )

    await client.post(
        "/tickets",
        json={
            "title": "Third ticket",
            "description": "Third test ticket",
            "status": "open",
            "priority": "medium",
            "assignee": "ana",
        },
    )

    response = await client.get("/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert data["by_status"]["open"] == 2
    assert data["by_status"]["closed"] == 1
    assert data["by_priority"]["high"] == 1
    assert data["by_priority"]["medium"] == 1
    assert data["by_priority"]["low"] == 1
