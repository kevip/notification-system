from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from notification_system.database import Base


def utc_now() -> datetime:
	return datetime.now(UTC)

class TimestampMixin:
	created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
	updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class SoftDeleteMixin:
	deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default= None )

class Notification(Base, TimestampMixin, SoftDeleteMixin):
	__tablename__ = "notification"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
	title: Mapped[str] = mapped_column(String(100))
	content: Mapped[str | None] = mapped_column(Text)

	channel_id: Mapped[int] = mapped_column(ForeignKey("notification_channel.id"))
	channel: Mapped[NotificationChannel] = relationship(back_populates="notifications")

	user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
	user: Mapped[User] = relationship(back_populates="notifications")

class NotificationChannel(Base):
	__tablename__ = "notification_channel"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
	title: Mapped[str] = mapped_column(String(100))
	notifications: Mapped[list[Notification]] = relationship(back_populates="channel")

class User(Base, TimestampMixin, SoftDeleteMixin):
	__tablename__ = "user"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
	first_name: Mapped[str] = mapped_column(String(100))
	last_name: Mapped[str] = mapped_column(String(100))
	username: Mapped[str] = mapped_column(String(100))
	email: Mapped[str] = mapped_column(String(255), unique=True, index= True)
	password: Mapped[str] = mapped_column(String(255))
	notifications: Mapped[list[Notification]] = relationship(back_populates="user")
