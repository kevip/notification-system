from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base, SoftDeleteMixin, TimestampMixin
lazy from auth.models import User


class Notification(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str | None] = mapped_column(Text)

    channel_id: Mapped[int] = mapped_column(ForeignKey("notification_channel.id"))
    channel: Mapped[NotificationChannel] = relationship(back_populates="notifications")

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped[User] = relationship(back_populates="notifications")

    notification_recipients: Mapped[list[NotificationRecipient]] = relationship(
        back_populates="notification"
    )


class NotificationChannel(Base):
    __tablename__ = "notification_channel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    notifications: Mapped[list[Notification]] = relationship(back_populates="channel")


class NotificationStatus(Base):
    __tablename__ = "notification_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    status: Mapped[str] = mapped_column(String(255), unique=True)

    notification_recipients: Mapped[list[NotificationRecipient]] = relationship(
        back_populates="status"
    )


class NotificationRecipient(Base, TimestampMixin):
    __tablename__ = "notification_recipient"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    notification_id: Mapped[int] = mapped_column(ForeignKey("notification.id"))
    notification: Mapped[Notification] = relationship(
        back_populates="notification_recipients"
    )

    status_id: Mapped[int] = mapped_column(ForeignKey("notification_status.id"))
    status: Mapped[NotificationStatus] = relationship(
        back_populates="notification_recipients"
    )

    delivery_attempts: Mapped[list[DeliveryAttempt]] = relationship(
        back_populates="notification_recipient"
    )
    # This is the phone number, email address or device token. Depends on the channel
    destination: Mapped[str] = mapped_column(String(255))
    metadata_: Mapped[str] = mapped_column(Text())
    next_attempt: Mapped[datetime | None] = mapped_column(DateTime)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)


# This table stores delivery attempts whether sending notification fails or not
class DeliveryAttempt(Base, TimestampMixin):
    __tablename__ = "delivery_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    description: Mapped[str | None] = mapped_column(Text())
    succeeded: Mapped[bool] = mapped_column(Boolean)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1)

    notification_recipient_id: Mapped[int] = mapped_column(
        ForeignKey("notification_recipient.id")
    )
    notification_recipient: Mapped[NotificationRecipient] = relationship(
        back_populates="delivery_attempts"
    )
