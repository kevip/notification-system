from sqlalchemy.orm import Session

from .models import Notification
from .schemas import CreateNotification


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
