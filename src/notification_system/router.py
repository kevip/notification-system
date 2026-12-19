from fastapi import APIRouter

from dependencies import CurrentUserDep, SessionDep

from .schemas import (
    CreateChannel,
    CreateNotification,
    CreateNotificationRecipient,
    NotificationRecipientResponse,
    NotificationResponse,
)
from .service import (
    create_channel,
    create_notification,
    get_notification_by_id,
    list_notifications,
    notify,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/", response_model=NotificationResponse)
async def post_notification(
    data: CreateNotification, db: SessionDep, user: CurrentUserDep
) -> NotificationResponse:
    notification = await create_notification(db, data, user.id)

    return notification


@router.post("/channel")
async def post_channel(data: CreateChannel, db: SessionDep, _: CurrentUserDep):
    channel = await create_channel(db, data)

    return channel


@router.post("/notify", response_model=NotificationRecipientResponse)
async def post_notify(
    payload: CreateNotificationRecipient, db: SessionDep, current_user: CurrentUserDep
):
    return await notify(db, payload, current_user)


@router.get("/", response_model=list[NotificationResponse])
async def get_notifications(
    db: SessionDep, current_user: CurrentUserDep
) -> list[NotificationResponse]:
    notifications = await list_notifications(db, current_user)
    return notifications


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int, db: SessionDep, current_user: CurrentUserDep
) -> NotificationResponse:
    notifications = await get_notification_by_id(db, current_user, notification_id)
    return notifications
