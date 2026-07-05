import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_stats_cache_is_invalidated_after_ticket_create(
    client: AsyncClient,
) -> None:
    await client.post(
        "/tickets",
        json={
            "title": "First ticket",
            "description": "First ticket description",
            "status": "open",
            "priority": "high",
            "assignee": "ines",
        },
    )

    first_stats_response = await client.get("/stats")
    assert first_stats_response.status_code == 200
    assert first_stats_response.json()["total"] == 1

    await client.post(
        "/tickets",
        json={
            "title": "Second ticket",
            "description": "Second ticket description",
            "status": "closed",
            "priority": "low",
            "assignee": "marko",
        },
    )

    second_stats_response = await client.get("/stats")
    assert second_stats_response.status_code == 200
    assert second_stats_response.json()["total"] == 2
