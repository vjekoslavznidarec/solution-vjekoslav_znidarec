import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.dummyjson_client import fetch_todos, fetch_users
from app.models.ticket import Ticket
from app.services.stats_service import invalidate_ticket_stats_cache
from app.services.transformer import transform_todo_to_ticket

logger = logging.getLogger(__name__)


async def sync_tickets_from_dummyjson(db: AsyncSession) -> dict[str, int]:
    todos, users = await asyncio.gather(
        fetch_todos(),
        fetch_users(),
    )

    logger.info(
        "Fetched %s todos and %s users from DummyJSON",
        len(todos),
        len(users),
    )

    users_by_id = {user["id"]: user["username"] for user in users}

    inserted = 0
    skipped = 0
    updated = 0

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

    invalidate_ticket_stats_cache()
    logger.info(
        "Sync finished: total=%s inserted=%s updated=%s skipped=%s",
        len(todos),
        inserted,
        updated,
        skipped,
    )

    return {
        "total": len(todos),
        "inserted": inserted,
        "skipped": skipped,
    }
