from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationBase(BaseModel):
    title: str = Field(min_length=5, max_length=100)
    content: str = Field(min_length=1)


class CreateNotification(NotificationBase):
    channel_id: int

class NotificationResponse(BaseModel):
    id: int
    title: str
    content: str
    channel_id: int
    created_at: datetime

class CreateChannel(BaseModel):
    name: str = Field(min_length=1)

class NotificationChannelResponse(BaseModel):
    id: int
    name: str

class NotificationMetadata(BaseModel):
    pass


class NotificationMetadataEmail(NotificationMetadata):
    recipient_name: str
    template: str
    subject: str


class NotificationMetadataSms(NotificationMetadata):
    country_code: str
    message: str


class NotificationMetadataPush(NotificationMetadata):
    title: str
    platform: str | None = None
    image_url: str | None = None
    message: str


class CreateNotificationRecipient(BaseModel):
    notification_id: int
    destination: str = Field(min_length=1, max_length=255)
    metadata_: str


class NotificationRecipientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    notification_id: int
    destination: str
    sent_at: datetime | None
