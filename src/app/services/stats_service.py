import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache.ttl_cache import ttl_cache
from app.models.ticket import Ticket

logger = logging.getLogger(__name__)

STATS_CACHE_KEY = "ticket_stats"


async def get_ticket_stats(db: AsyncSession) -> dict:
    cached_stats = ttl_cache.get(STATS_CACHE_KEY)

    if cached_stats is not None:
        logger.info("Returning ticket stats from cache")
        return cached_stats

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

    stats = {
        "total": total or 0,
        "by_status": by_status,
        "by_priority": by_priority,
    }

    ttl_cache.set(STATS_CACHE_KEY, stats)
    logger.info("Ticket stats cached")

    return stats


def invalidate_ticket_stats_cache() -> None:
    ttl_cache.delete(STATS_CACHE_KEY)
    logger.info("Ticket stats cache invalidated")
