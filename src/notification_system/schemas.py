from pydantic import BaseModel, Field


class NotificationBase(BaseModel):
    title: str = Field(min_length=5, max_length=100)
    content: str = Field(min_length=1)


class CreateNotification(NotificationBase):
    user_id: int
    channel_id: int


class CreateChannel(BaseModel):
    name: str = Field(min_length=1)


class NotificationRecipient(BaseModel):
    destination: str
    metadata_: str
    next_attempt: str
    sent_at: str

class CreateNotificationRecipient(NotificationRecipient):
    notification_id: int
    status_id: int

class NotificationResponse(NotificationBase):
    pass


class Token(BaseModel):
    access_token: str
    token_type: str
