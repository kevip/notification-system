from fastapi import APIRouter

from dependencies import CurrentUserDep, SessionDep

from .schemas import (
    CreateChannel,
    CreateNotification,
    CreateNotificationRecipient,
    NotificationBase,
    NotificationRecipientResponse,
)
from .service import create_channel, create_notification, notify

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/")
async def post_notification(data: CreateNotification, db: SessionDep, _: CurrentUserDep) -> NotificationBase:
    notification = await create_notification(db, data)

    return notification


@router.post("/channel")
async def post_channel(data: CreateChannel, db: SessionDep, _: CurrentUserDep):
    channel = await create_channel(db, data)

    return channel


@router.post("/notify", response_model=NotificationRecipientResponse)
async def post_notify(payload: CreateNotificationRecipient, db: SessionDep, _: CurrentUserDep):
    return await notify(db, payload)
