from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.auth import AuthenticatedUser
from app.schemas.ticket import (
    TicketCreate,
    TicketDetail,
    TicketPage,
    TicketPriority,
    TicketStatus,
    TicketUpdate,
)
from app.services.ticket_service import (
    create_ticket,
    get_ticket_by_id,
    list_tickets,
    search_tickets,
    update_ticket,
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


@router.patch("/{ticket_id}", response_model=TicketDetail)
async def update_existing_ticket(
    ticket_id: int,
    ticket_in: TicketUpdate,
    _current_user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    ticket = await get_ticket_by_id(
        db=db,
        ticket_id=ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    update_data = ticket_in.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update",
        )

    updated_ticket = await update_ticket(
        db=db,
        ticket=ticket,
        update_data=update_data,
    )

    return updated_ticket


@router.post("", response_model=TicketDetail, status_code=201)
async def create_new_ticket(
    ticket_in: TicketCreate,
    _current_user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = ticket_in.model_dump()
    data["source_json"] = None

    ticket = await create_ticket(
        db=db,
        ticket_data=data,
    )

    return ticket
