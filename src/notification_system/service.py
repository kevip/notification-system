from sqlalchemy.orm import Session

from .models import Notification, NotificationChannel
from .schemas import CreateChannel, CreateNotification
from .strategies.context import Context

# from .strategies.email_strategy import EmailStrategy
# from .strategies.push_strategy import PushStrategy
from .strategies.sms_strategy import SmsStrategy


async def create_notification(db: Session, data: CreateNotification) -> Notification:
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


async def create_channel(db: Session, data: CreateChannel) -> NotificationChannel:
    channel = NotificationChannel(name=data.name)
    db.add(channel)

    await db.commit()

    await db.refresh(channel)

    return channel


def notify() -> None:
    context = Context(SmsStrategy())

    context.execute()
