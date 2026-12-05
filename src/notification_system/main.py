from fastapi import FastAPI

from notification_system.schemas import UserResponse

app = FastAPI(title="Notifications app")

@app.get("/api/users", response_model=UserResponse)
def get_users():
	return [1,2,3]