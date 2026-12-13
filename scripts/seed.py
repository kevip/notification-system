import asyncio

from faker import Faker

from auth.service import hash_password
from database import AsyncSessionLocal

# from sqlalchemy.sql import select
import notification_system.models  # noqa: F401  # registers Notification so User's relationship resolves
from auth.models import User


async def seed() -> None:
    async with AsyncSessionLocal() as session:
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
