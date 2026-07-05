import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.auth import AuthenticatedUser
from app.schemas.sync import SyncResult
from app.services.sync_service import sync_tickets_from_dummyjson

router = APIRouter(
    prefix="/sync",
    tags=["Sync"],
)


@router.post("", response_model=SyncResult)
async def sync_tickets(
    _current_user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await sync_tickets_from_dummyjson(db)
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"DummyJSON service error: {exc}",
        ) from exc
