import os

from twilio.rest import Client

from config import settings

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("sms")
class SmsStrategy(Strategy):
    def notify(self):
        print("Sms notification: ", settings.TWILIO_API_KEY)
        client = Client(settings.TWILIO_API_KEY, settings.TWILIO_API_SECRET, settings.TWILIO_ACCOUNT_SID)
        message = client.messages.create(
            body="sms_account_alerts",
            from_= settings.TWILIO_FROM_NUMBER,
            to="+51932622044"
        )
        print("Sms notification: ", message.body)
