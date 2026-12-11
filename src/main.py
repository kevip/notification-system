from typing import Annotated

from fastapi import Depends, FastAPI, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from notification_system.models import User
from notification_system.router import router as notification_router
from notification_system.schemas import UserResponse

app = FastAPI(title="Notifications app")

app.include_router(notification_router)


@app.get("/api/users", response_model=list[UserResponse])
async def get_users(request: Request, db: Annotated[AsyncSession, Depends(get_db)]):
    query = select(User).where(User.deleted_at.is_(None))
    result = await db.execute(query)
    users = result.scalars().all()

    return users
