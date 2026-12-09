from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
	first_name: str = Field(min_length=1, max_length=100)
	last_name: str = Field(min_length=1, max_length=100)
	username: str = Field(min_length=1, max_length=100)
	email: EmailStr

class CreateUser(UserBase):
	hash_password: str = Field(min_length=5, max_length=255)


class UserResponse(UserBase):
	model_config = ConfigDict(from_attributes=True, extra='forbid')

	id: int

class UserWithNotificationsResponse(UserResponse):
    notifications: list[NotificationResponse] = []

class UpdateUser(UserBase):
	has_password: str = Field(min_length=5, max_length=255)

class DeleteUser:
	id: int

class NotificationBase(BaseModel):
	title: str
	content: str

class CreateNotification(NotificationBase):
	created_at: str
	updated_at: str

class UpdateNotification(NotificationBase):
	pass

class DeleteNotification(NotificationBase):
	pass

class NotificationChannel:
	pass

class NotificationResponse(NotificationBase):
	pass

class Token(BaseModel):
	access_token: str
	token_type: str