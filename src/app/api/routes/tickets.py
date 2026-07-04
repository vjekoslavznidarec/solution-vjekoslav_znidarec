from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.ticket import (
    TicketDetail,
    TicketPage,
    TicketPriority,
    TicketStatus,
)
from app.services.ticket_service import (
    get_ticket_by_id,
    list_tickets,
    search_tickets,
)

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)


@router.get("", response_model=TicketPage)
async def read_tickets(
    status: TicketStatus | None = Query(default=None),
    priority: TicketPriority | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    items, total = await list_tickets(
        db=db,
        limit=limit,
        offset=offset,
        status=status,
        priority=priority,
    )

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/search", response_model=TicketPage)
async def search_ticket_by_title(
    q: str = Query(..., min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    items, total = await search_tickets(
        db=db,
        q=q,
        limit=limit,
        offset=offset,
    )

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/{ticket_id}", response_model=TicketDetail)
async def read_ticket(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
):
    ticket = await get_ticket_by_id(db=db, ticket_id=ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    return ticket