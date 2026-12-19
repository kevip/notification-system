from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth.models import User

from .models import (
    Notification,
    NotificationChannel,
    NotificationRecipient,
    NotificationStatus,
)
from .schemas import CreateChannel, CreateNotification, CreateNotificationRecipient
from .strategies.registry import REGISTRY_STRATEGIES


async def create_notification(
    db: AsyncSession, data: CreateNotification, user_id: int
) -> Notification:
    notification = Notification(
        title=data.title,
        content=data.content,
        channel_id=data.channel_id,
        user_id=user_id,
    )
    db.add(notification)

    await db.commit()

    await db.refresh(notification)

    return notification


async def create_channel(db: AsyncSession, data: CreateChannel) -> NotificationChannel:
    channel = NotificationChannel(name=data.name)
    db.add(channel)

    await db.commit()

    await db.refresh(channel)

    return channel


async def notify(
    db: AsyncSession, payload: CreateNotificationRecipient, current_user: User
) -> NotificationRecipient:
    notification = await db.get(
        Notification,
        payload.notification_id,
        options=[selectinload(Notification.channel)],
    )
    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if notification.user_id != current_user.id:
        raise HTTPException(
            status_code=401, detail="User is not authorized to send this notification"
        )
    # get the strategy
    strategy = REGISTRY_STRATEGIES.get(notification.channel.name)
    if strategy is None:
        raise HTTPException(
            status_code=400,
            detail=f"Strategy {notification.channel.name} not found",
        )

    # create the notification recipient
    notification_recipient = build_notification_recipient(payload, notification)
    # send notification
    try:
        await strategy().notify(notification_recipient)
        # set notification status
        notification_recipient.status = await _get_status(db, "sent")
        # commit the notification
        db.add(notification_recipient)
        await db.commit()
        await db.refresh(notification_recipient)
    except:  # noqa: E722, S110
        # register fail adding a row in DeliveryAttempt(description)
        pass

    return notification_recipient


def build_notification_recipient(
    payload: CreateNotificationRecipient, notification: Notification
) -> NotificationRecipient:
    return NotificationRecipient(
        destination=payload.destination,
        notification=notification,
        metadata_=payload.metadata_,
    )


async def _get_status(db: AsyncSession, name: str):
    status = await db.scalar(
        select(NotificationStatus).where(NotificationStatus.status == name)
    )
    if status is None:
        raise RuntimeError(f"Status {name} not found")
    return status


async def list_notifications(
    db: AsyncSession, current_user: User
) -> list[Notification]:
    result = await db.scalars(
        select(Notification).where(Notification.user_id == current_user.id)
    )
    notifications = result.all()
    return notifications


async def get_notification_by_id(
    db: AsyncSession, current_user: User, notification_id: int
) -> Notification:
    result = await db.scalar(
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .where(Notification.id == notification_id)
    )
    # notifications = result
    return result
