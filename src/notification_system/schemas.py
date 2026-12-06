from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
	first_name: str = Field(min_length=1, max_length=100)
	last_name: str = Field(min_length=1, max_length=100)
	username: str = Field(min_length=1, max_length=100)
	email: EmailStr

class CreateUser(UserBase):
	password: str = Field(min_length=5, max_length=255)

class UserResponse(UserBase):
	id: int
	model_config = ConfigDict(from_attributes=True)

class UserWithNotificationsResponse(UserResponse):
    notifications: list[NotificationResponse] = []

class UpdateUser(UserBase):
	pass

class DeleteUser(UserBase):
	pass

class NotificationBase(BaseModel):
	pass

class CreateNotification(NotificationBase):
	pass

class UpdateNotification(NotificationBase):
	pass

class DeleteNotification(NotificationBase):
	pass

class NotificationChannel:
	pass

class NotificationResponse(NotificationBase):
	pass