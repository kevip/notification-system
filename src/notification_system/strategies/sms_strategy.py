from twilio.http.async_http_client import AsyncTwilioHttpClient
from twilio.rest import Client

from config import settings
from notification_system.models import NotificationRecipient
from notification_system.schemas import NotificationMetadataSms

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("sms")
class SmsStrategy(Strategy):
    metadata_model = NotificationMetadataSms

    async def notify(self, data: NotificationRecipient):
        http_client = AsyncTwilioHttpClient()
        client = Client(
            settings.TWILIO_API_KEY,
            settings.TWILIO_API_SECRET,
            settings.TWILIO_ACCOUNT_SID,
            http_client=http_client,
        )
        try:
            await client.messages.create_async(
                body="sms_account_alerts",  # trial only accecepts some template names.
                from_=settings.TWILIO_FROM_NUMBER,
                to=data.destination,
            )
        finally:
            await http_client.close()
