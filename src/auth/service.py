from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.models import User
from auth.schemas import CreateUser

from .security import hash_password, verify_password


async def create_user(data: User, db: AsyncSession) -> CreateUser:
    query = select(User).where(User.email == data.email)
    existing_email = await db.scalar(query)
    if existing_email:
        raise HTTPException(status_code=400, detail="email already registered")
    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        username=data.username,
        password_hash=hash_password(data.password_hash),
        email=data.email,
    )
    db.add(user)

    await db.commit()

    await db.refresh(user)

    return user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    user = await db.scalar(select(User).where(User.email == email))

    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not authorized"
        )

    return user
