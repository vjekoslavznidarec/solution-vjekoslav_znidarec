import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_ticket(client: AsyncClient) -> None:
    response = await client.post(
        "/tickets",
        json={
            "title": "Cannot log in",
            "description": "Login fails after password reset.",
            "status": "open",
            "priority": "high",
            "assignee": "ines",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Cannot log in"
    assert data["status"] == "open"
    assert data["priority"] == "high"
    assert data["assignee"] == "ines"
    assert data["source_json"] is None


@pytest.mark.asyncio
async def test_patch_ticket_updates_only_sent_fields(client: AsyncClient) -> None:
    create_response = await client.post(
        "/tickets",
        json={
            "title": "Printer issue",
            "description": "Printer does not work.",
            "status": "open",
            "priority": "medium",
            "assignee": "marko",
        },
    )

    ticket_id = create_response.json()["id"]

    patch_response = await client.patch(
        f"/tickets/{ticket_id}",
        json={
            "status": "closed",
        },
    )

    assert patch_response.status_code == 200

    data = patch_response.json()
    assert data["title"] == "Printer issue"
    assert data["description"] == "Printer does not work."
    assert data["status"] == "closed"
    assert data["priority"] == "medium"
    assert data["assignee"] == "marko"


@pytest.mark.asyncio
async def test_get_missing_ticket_returns_404(client: AsyncClient) -> None:
    response = await client.get("/tickets/999")

    assert response.status_code == 404
