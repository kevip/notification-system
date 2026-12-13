from fastapi import FastAPI

from auth.router import router as auth_user
from notification_system.router import router as notification_router
from notification_system.strategies import set_strategies

app = FastAPI(title="Notifications app")

app.include_router(notification_router)
app.include_router(auth_user)

set_strategies()
