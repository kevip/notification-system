from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from auth.models import User
from auth.schemas import AccessToken, UserResponse
from dependencies import CurrentUserDep, SessionDep

from .schemas import CreateUser
from .security import create_access_token
from .service import authenticate_user, create_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/users", response_model=UserResponse)
async def post_user(data: CreateUser, session: SessionDep) -> UserResponse:
    user = await create_user(data, session)

    return user


@router.get("/users", response_model=list[UserResponse])
async def get_users(db: SessionDep, _: CurrentUserDep):
    query = select(User).where(User.deleted_at.is_(None))
    result = await db.execute(query)
    users = result.scalars().all()

    return users


@router.post("/token", response_model=AccessToken)
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: SessionDep):

    user = await authenticate_user(db, form.username, form.password)
    access_token = create_access_token(subject=f"{user.id}")
    return AccessToken(access_token=access_token)
