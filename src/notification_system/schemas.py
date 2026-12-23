from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationBase(BaseModel):
    title: str = Field(min_length=5, max_length=100)
    content: str = Field(min_length=1)


class CreateNotification(NotificationBase):
    channel_id: int
    recipient: CreateNotificationRecipientBase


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
    model_config = ConfigDict(extra="forbid")


class NotificationMetadataEmail(NotificationMetadata):
    recipient_name: str
    subject: str


class NotificationMetadataSms(NotificationMetadata):
    country_code: str


class NotificationMetadataPush(NotificationMetadata):
    platform: str | None = None
    image_url: str | None = None


class CreateNotificationRecipientBase(BaseModel):
    destination: str = Field(min_length=1, max_length=255)
    metadata_: str = Field(
        title="This is the first title",
        description=("Serialized JSON as a string."),
        examples=[
            NotificationMetadataPush(
                platform="IOS", image_url="https://imageurl/..."
            ).model_dump_json(),
            NotificationMetadataEmail(
                recipient_name="John",
                subject="Wellcome John!",
            ).model_dump_json(),
            NotificationMetadataSms(country_code="+51").model_dump_json(),
        ],
    )


class CreateNotificationRecipient(CreateNotificationRecipientBase):
    notification_id: int


class NotificationRecipientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    notification_id: int
    destination: str
    sent_at: datetime | None


class CreateDeliveryAttempt(BaseModel):
    description: str | None = None
    recipient_id: int
    succeeded: bool
    attempt_number: int = 1


class UpdateNotification(BaseModel):
    title: str | None = Field(default=None, min_length=5, max_length=100)
    content: str | None = Field(default=None, min_length=1)
    channel_id: int | None = None
    recipient: UpdateNotificationRecipientBase | None = None


class UpdateNotificationRecipientBase(BaseModel):
    id: int
    destination: str | None = Field(default=None, min_length=1, max_length=255)
    metadata_: str | None = None
