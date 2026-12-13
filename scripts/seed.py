import asyncio

from faker import Faker
from sqlalchemy.dialects.postgresql import insert as pg_insert

from auth.models import User
from auth.service import hash_password
from database import AsyncSessionLocal
from notification_system.models import NotificationStatus


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(
            pg_insert(NotificationStatus)
            .values([{"status": s} for s in ("sent", "failed")])
            .on_conflict_do_nothing()
        )

        users: list[User] = []
        for _ in range(10):
            faker = Faker()
            user = User(
                first_name=faker.name(),
                last_name=faker.last_name(),
                username=faker.user_name(),
                email=faker.email(),
                password_hash=hash_password(faker.password()),
            )
            users.append(user)
        session.add_all(users)
        await session.commit()
        print("session")


if __name__ == "__main__":
    asyncio.run(seed())
