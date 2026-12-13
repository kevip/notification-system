from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db

from .schemas import (
    CreateChannel,
    CreateNotification,
    NotificationBase,
    NotificationResponse,
)
from .service import create_channel, create_notification, notify

router = APIRouter(prefix="/notifications", tags=["Notifications"])
Session = Annotated[AsyncSession, Depends(get_db)]


@router.get("/", response_model=list[NotificationResponse])
def notifications():
    return []


@router.post("/")
async def post_notification(data: CreateNotification, db: Session) -> NotificationBase:
    notification = await create_notification(db, data)

    return notification


@router.post("/channel")
async def post_channel(data: CreateChannel, db: Session):
    channel = await create_channel(db, data)

    return channel


@router.post("/notify")
async def post_notify():
    notify()
    return []
