from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.stats import TicketStats
from app.services.stats_service import get_ticket_stats

router = APIRouter(tags=["Stats"])


@router.get("/stats", response_model=TicketStats)
async def read_ticket_stats(
    db: AsyncSession = Depends(get_db),
):
    return await get_ticket_stats(db=db)
