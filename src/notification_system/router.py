from fastapi import APIRouter, BackgroundTasks, status

from dependencies import CurrentUserDep, SessionDep

from .schemas import (
    CreateChannel,
    CreateNotification,
    CreateNotificationRecipient,
    NotificationChannelResponse,
    NotificationRecipientResponse,
    NotificationResponse,
    UpdateNotification,
)
from .service import (
    create_channel,
    create_notification,
    deliver_notification,
    get_notification_by_id,
    list_notifications,
    notify,
    soft_delete_notification,
    update_notification,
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


@router.put("/{notification_id}", response_model=NotificationResponse)
async def put_notification(
    notification_id: int,
    data: UpdateNotification,
    db: SessionDep,
    current_user: CurrentUserDep,
) -> NotificationResponse:
    notification = await update_notification(db, current_user, notification_id, data)
    return notification


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: int, db: SessionDep, current_user: CurrentUserDep
) -> None:
    await soft_delete_notification(db, current_user, notification_id)
