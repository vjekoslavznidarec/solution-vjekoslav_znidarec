import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.dummyjson_client import fetch_todos, fetch_users
from app.models.ticket import Ticket
from app.services.transformer import transform_todo_to_ticket


async def sync_tickets_from_dummyjson(db: AsyncSession) -> dict[str, int]:
    todos, users = await asyncio.gather(
        fetch_todos(),
        fetch_users(),
    )

    users_by_id = {
        user["id"]: user["username"]
        for user in users
    }


    inserted = 0
    skipped = 0

    for todo in todos:
        existing_ticket = await db.get(Ticket, todo["id"])

        if existing_ticket is not None:
            skipped += 1
            continue

        assignee = users_by_id.get(todo["userId"])
        ticket_data = transform_todo_to_ticket(todo, assignee)

        ticket = Ticket(**ticket_data)
        db.add(ticket)
        inserted += 1

    await db.commit()

    return {
        "total": len(todos),
        "inserted": inserted,
        "skipped": skipped,
    }