import asyncio

from faker import Faker
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.models import User
from auth.security import hash_password
from database import AsyncSessionLocal
from notification_system.models import (
    Notification,
    NotificationChannel,
    NotificationStatus,
)

STATUSES = ("sent", "failed", "pending")
CHANNELS = ("email", "sms", "push_notification")  # must match @register_strategy names


async def seed_missing(session: AsyncSession, column, values) -> None:
    existing = set(await session.scalars(select(column)))
    model = column.class_
    session.add_all(model(**{column.key: v}) for v in values if v not in existing)


async def seed_users(session: AsyncSession, count: int = 10) -> None:
    faker = Faker()
    session.add_all(
        User(
            first_name=faker.first_name(),
            last_name=faker.last_name(),
            username=faker.unique.user_name(),
            email=faker.unique.email(),
            password_hash=hash_password(faker.password()),
        )
        for _ in range(count)
    )


async def seed_notifications(session: AsyncSession) -> None:
    await session.flush() 
    user = await session.scalar(select(User).order_by(func.random()).limit(1))
    channels = await session.scalars(
        select(NotificationChannel).where(NotificationChannel.name.in_(CHANNELS))
    )
    session.add_all(
        Notification(
            title=f"Test {channel.name} notification",
            content=f"Seeded notification for the {channel.name} channel",
            channel=channel,
            user=user,
        )
        for channel in channels
    )


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed_missing(session, NotificationStatus.status, STATUSES)
        await seed_missing(session, NotificationChannel.name, CHANNELS)
        await seed_users(session)
        await seed_notifications(session)
        await session.commit()
    print("Seed completed")


if __name__ == "__main__":
    asyncio.run(main())
