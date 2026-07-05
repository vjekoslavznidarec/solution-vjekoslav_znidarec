from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket


async def get_ticket_stats(db: AsyncSession) -> dict:
    total = await db.scalar(
        select(func.count()).select_from(Ticket),
    )

    status_result = await db.execute(
        select(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status),
    )

    priority_result = await db.execute(
        select(Ticket.priority, func.count(Ticket.id)).group_by(Ticket.priority),
    )

    by_status = {
        "open": 0,
        "closed": 0,
    }

    by_priority = {
        "low": 0,
        "medium": 0,
        "high": 0,
    }

    for status, count in status_result.all():
        by_status[status] = count

    for priority, count in priority_result.all():
        by_priority[priority] = count

    return {
        "total": total or 0,
        "by_status": by_status,
        "by_priority": by_priority,
    }
