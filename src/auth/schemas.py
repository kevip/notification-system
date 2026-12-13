from pydantic import BaseModel, ConfigDict, EmailStr, Field

from notification_system.schemas import NotificationResponse


class UserBase(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    username: str = Field(min_length=1, max_length=100)
    email: EmailStr


class CreateUser(UserBase):
    password_hash: str = Field(min_length=5, max_length=255)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int


class UserWithNotificationsResponse(UserResponse):
    notifications: list[NotificationResponse] = []


class UpdateUser(UserBase):
    password_hash: str = Field(min_length=5, max_length=255)


class DeleteUser:
    id: int
