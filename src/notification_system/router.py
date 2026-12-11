from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db

from .schemas import CreateNotification, NotificationBase, NotificationResponse
from .service import create_notification

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/", response_model=list[NotificationResponse])
def notifications():
    return []


@router.post("/")
async def post_notification(
    data: CreateNotification, db: Annotated[AsyncSession, Depends(get_db)]
) -> NotificationBase:
    notification = await create_notification(db, data)

    return notification
