import logging

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket
from app.services.stats_service import invalidate_ticket_stats_cache

logger = logging.getLogger(__name__)


def _short_description(ticket: Ticket) -> str:
    text = ticket.description or ticket.title
    return text[:100]


def _apply_ticket_filters(
    statement: Select,
    status: str | None = None,
    priority: str | None = None,
) -> Select:
    if status is not None:
        statement = statement.where(Ticket.status == status)

    if priority is not None:
        statement = statement.where(Ticket.priority == priority)

    return statement


async def list_tickets(
    db: AsyncSession,
    limit: int,
    offset: int,
    status: str | None = None,
    priority: str | None = None,
) -> tuple[list[dict], int]:
    query = select(Ticket).order_by(Ticket.id)
    query = _apply_ticket_filters(query, status=status, priority=priority)

    count_query = select(func.count(Ticket.id))
    count_query = _apply_ticket_filters(count_query, status=status, priority=priority)

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    result = await db.execute(query.offset(offset).limit(limit))
    tickets = result.scalars().all()

    items = [
        {
            "id": ticket.id,
            "title": ticket.title,
            "status": ticket.status,
            "priority": ticket.priority,
            "description": _short_description(ticket),
        }
        for ticket in tickets
    ]

    return items, total


async def get_ticket_by_id(
    db: AsyncSession,
    ticket_id: int,
) -> Ticket | None:
    return await db.get(Ticket, ticket_id)


async def search_tickets(
    db: AsyncSession,
    q: str,
    limit: int,
    offset: int,
) -> tuple[list[dict], int]:
    search_pattern = f"%{q}%"

    query = select(Ticket).where(Ticket.title.ilike(search_pattern)).order_by(Ticket.id)

    count_query = select(func.count(Ticket.id)).where(
        Ticket.title.ilike(search_pattern)
    )

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    result = await db.execute(query.offset(offset).limit(limit))
    tickets = result.scalars().all()

    items = [
        {
            "id": ticket.id,
            "title": ticket.title,
            "status": ticket.status,
            "priority": ticket.priority,
            "description": _short_description(ticket),
        }
        for ticket in tickets
    ]

    return items, total


async def create_ticket(
    db: AsyncSession,
    ticket_data: dict,
) -> Ticket:
    ticket = Ticket(**ticket_data)

    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    invalidate_ticket_stats_cache()
    logger.info("Created ticket id=%s", ticket.id)

    return ticket


async def update_ticket(
    db: AsyncSession,
    ticket: Ticket,
    update_data: dict,
) -> Ticket:
    for field, value in update_data.items():
        setattr(ticket, field, value)

    await db.commit()
    await db.refresh(ticket)

    invalidate_ticket_stats_cache()
    logger.info(
        "Updated ticket id=%s fields=%s",
        ticket.id,
        sorted(update_data.keys()),
    )

    return ticket
