from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
	first_name: str = Field(min_length=1, max_length=100)
	last_name: str = Field(min_length=1, max_length=100)
	username: str = Field(min_length=1, max_length=100)
	email: EmailStr

class CreateUser(UserBase):
	password_hash: str = Field(min_length=5, max_length=255)


class UserResponse(UserBase):
	model_config = ConfigDict(from_attributes=True, extra='forbid')

	id: int

class UserWithNotificationsResponse(UserResponse):
    notifications: list[NotificationResponse] = []

class UpdateUser(UserBase):
	password_hash: str = Field(min_length=5, max_length=255)

class DeleteUser:
	id: int

class NotificationBase(BaseModel):
	title: str = Field(min_length=5, max_length=100)
	content: str = Field(min_length=1)

class CreateNotification(NotificationBase):
  user_id: int
  channel_id: int

class DeleteNotification(NotificationBase):
	pass

class NotificationChannel:
	pass

class NotificationResponse(NotificationBase):
	pass

class Token(BaseModel):
	access_token: str
	token_type: str