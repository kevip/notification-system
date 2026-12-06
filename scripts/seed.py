import asyncio

from faker import Faker

from notification_system.database import AsyncSessionLocal

#from sqlalchemy.sql import select
from notification_system.models import User


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        users: list[User] = []
        for i in range(10):
            faker = Faker()
            user = User(
							first_name = faker.name(),
							last_name = faker.last_name(),
							username = faker.user_name(),
							email = faker.email(),
              password = faker.password()
						)
            users.append(user)
        session.add_all(users)
        await session.commit()
        print("session")

if __name__ == "__main__":
	asyncio.run(seed())
