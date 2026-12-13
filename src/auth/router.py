from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.schemas import UserResponse
from database import get_db
from auth.models import User

from .schemas import CreateUser
from .service import create_user

router = APIRouter(prefix="/auth", tags=["Auth"])
Session = Annotated[AsyncSession, Depends(get_db)]


@router.post("/users", response_model=UserResponse)
async def post_user(data: CreateUser, session: Session) -> UserResponse:
    user = await create_user(data, session)

    return user


@router.get("/users", response_model=list[UserResponse])
async def get_users(_: Request, db: Session):
    query = select(User).where(User.deleted_at.is_(None))
    result = await db.execute(query)
    users = result.scalars().all()

    return users
