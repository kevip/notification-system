import json
import logging
from collections.abc import Sequence

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth.models import User
from database import AsyncSessionLocal

from .models import (
    DeliveryAttempt,
    Notification,
    NotificationChannel,
    NotificationRecipient,
    NotificationStatus,
)
from .schemas import (
    CreateChannel,
    CreateDeliveryAttempt,
    CreateNotification,
    CreateNotificationRecipient,
    UpdateNotification,
    UpdateNotificationRecipientBase,
)
from .strategies.registry import REGISTRY_STRATEGIES

logger = logging.getLogger(__name__)


async def create_notification(
    db: AsyncSession, data: CreateNotification, user: User
) -> tuple[Notification, NotificationRecipient]:
    notification = Notification(
        title=data.title,
        content=data.content,
        channel_id=data.channel_id,
        user_id=user.id,
    )

    db.add(notification)

    await db.flush()

    payload = CreateNotificationRecipient(
        notification_id=notification.id,
        **data.recipient.model_dump(),
    )
    recipient = await notify(db, payload, user)

    return notification, recipient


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
        populate_existing=True,
    )
    if (
        notification is None
        or notification.user_id != current_user.id
        or notification.deleted_at is not None
    ):
        raise HTTPException(status_code=404, detail="Notification not found")
    _validate_metadata(notification.channel.name, payload.metadata_)
    pending = await _get_status(db, "pending")
    # create the notification recipient
    notification_recipient = build_notification_recipient(payload, notification)
    # set notification status to pending, so a background task will process the notification later
    notification_recipient.status = pending
    # commit the notification
    db.add(notification_recipient)
    await db.commit()
    await db.refresh(notification_recipient)

    return notification_recipient


def _validate_metadata(channel_name: str, metadata: str) -> None:
    # get the strategy
    strategy = REGISTRY_STRATEGIES.get(channel_name)
    if strategy is None:
        raise HTTPException(
            status_code=400,
            detail=f"Strategy {channel_name} not found",
        )

    try:
        strategy.metadata_model.model_validate_json(metadata)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid metadata for strategy {channel_name}: {exc}",
        ) from exc


async def deliver_notification(recipient_id: int):
    async with AsyncSessionLocal() as db:
        recipient = await db.get(
            NotificationRecipient,
            recipient_id,
            options=[
                selectinload(NotificationRecipient.notification).selectinload(
                    Notification.channel
                )
            ],
        )
        strategy = REGISTRY_STRATEGIES.get(recipient.notification.channel.name)
        try:
            await strategy().notify(recipient)
        except Exception as exc:
            logger.exception("Delivery failed for recipient %s", recipient_id)
            recipient.status = await _get_status(db, "failed")
            error = {"type": type(exc).__name__, "message": str(exc)}
            register_delivery_attempt(
                db,
                CreateDeliveryAttempt(
                    recipient_id=recipient_id,
                    succeeded=False,
                    description=json.dumps(error, indent=2),
                ),
            )
        else:
            recipient.status = await _get_status(db, "sent")
            recipient.sent_at = func.now()
            register_delivery_attempt(
                db,
                CreateDeliveryAttempt(
                    recipient_id=recipient_id,
                    succeeded=True,
                ),
            )

        await db.commit()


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
        select(Notification)
        .where(
            Notification.user_id == current_user.id, Notification.deleted_at.is_(None)
        )
        .order_by(Notification.created_at.desc())
    )
    notifications = result.all()
    return notifications


async def get_notification_by_id(
    db: AsyncSession, current_user: User, notification_id: int
) -> Notification:
    notification = await db.scalar(
        select(Notification).where(
            Notification.user_id == current_user.id,
            Notification.id == notification_id,
            Notification.deleted_at.is_(  # this condition avoids soft deleted notifications
                None
            ),
        )
    )
    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification


def register_delivery_attempt(db: AsyncSession, payload: CreateDeliveryAttempt):
    attempt = DeliveryAttempt(
        description=payload.description,
        notification_recipient_id=payload.recipient_id,
        succeeded=payload.succeeded,
        attempt_number=payload.attempt_number,
    )
    db.add(attempt)


async def update_notification(
    db: AsyncSession, current_user: User, notification_id: int, data: UpdateNotification
) -> Notification:
    notification = await get_notification_by_id(db, current_user, notification_id)
    changes = data.model_dump(exclude_none=True, exclude={"recipient"})

    if data.channel_id is not None or data.recipient is not None:
        channel = await db.get(
            NotificationChannel, changes.get("channel_id", notification.channel_id)
        )
        if channel is None:
            raise HTTPException(status_code=404, detail="Channel not found")

        result = await db.scalars(
            select(NotificationRecipient).where(
                NotificationRecipient.notification_id == notification.id
            )
        )
        recipients = result.all()
        if data.recipient is not None:
            _update_recipient(recipients, data.recipient)
        # metadata depends on the channel, so every recipient must match it
        for recipient in recipients:
            _validate_metadata(channel.name, recipient.metadata_)

    for field, value in changes.items():
        setattr(notification, field, value)

    await db.commit()
    await db.refresh(notification)

    return notification


def _update_recipient(
    recipients: Sequence[NotificationRecipient], data: UpdateNotificationRecipientBase
) -> None:
    recipient = next((r for r in recipients if r.id == data.id), None)
    if recipient is None:
        raise HTTPException(status_code=404, detail="Recipient not found")
    for field, value in data.model_dump(exclude_none=True, exclude={"id"}).items():
        setattr(recipient, field, value)


async def soft_delete_notification(
    db: AsyncSession, current_user: User, notification_id: int
) -> None:
    notification = await get_notification_by_id(db, current_user, notification_id)
    notification.deleted_at = func.now()
    await db.commit()
