from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .models import (
    Notification,
    NotificationChannel,
    NotificationRecipient,
    NotificationStatus,
)
from .schemas import CreateChannel, CreateNotification, CreateNotificationRecipient
from .strategies.registry import REGISTRY_STRATEGIES


async def create_notification(
    db: AsyncSession, data: CreateNotification
) -> Notification:
    notification = Notification(
        title=data.title,
        content=data.content,
        channel_id=data.channel_id,
        user_id=data.user_id,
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
    db: AsyncSession, payload: CreateNotificationRecipient
) -> NotificationRecipient:
    notification = await db.get(
        Notification,
        payload.notification_id,
        options=[selectinload(Notification.channel)],
    )
    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")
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
