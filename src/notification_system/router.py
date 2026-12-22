from fastapi import APIRouter, BackgroundTasks, status

from dependencies import CurrentUserDep, SessionDep

from .schemas import (
    CreateChannel,
    CreateNotification,
    CreateNotificationRecipient,
    NotificationChannelResponse,
    NotificationRecipientResponse,
    NotificationResponse,
)
from .service import (
    create_channel,
    create_notification,
    deliver_notification,
    get_notification_by_id,
    list_notifications,
    notify,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/", response_model=NotificationResponse)
async def post_notification(
    data: CreateNotification,
    db: SessionDep,
    user: CurrentUserDep,
    background_tasks: BackgroundTasks,
) -> NotificationResponse:
    notification, recipient = await create_notification(db, data, user)

    background_tasks.add_task(deliver_notification, recipient.id)

    return notification


@router.post("/channel", response_model=NotificationChannelResponse)
async def post_channel(data: CreateChannel, db: SessionDep, _: CurrentUserDep):
    channel = await create_channel(db, data)

    return channel


@router.post(
    "/notify",
    response_model=NotificationRecipientResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def post_notify(
    payload: CreateNotificationRecipient,
    db: SessionDep,
    current_user: CurrentUserDep,
    background_tasks: BackgroundTasks,
):
    # create the notification recipient first
    recipient = await notify(db, payload, current_user)
    # then deliver the notification
    background_tasks.add_task(deliver_notification, recipient.id)
    return recipient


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
