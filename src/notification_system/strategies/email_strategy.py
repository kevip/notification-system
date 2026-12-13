from notification_system.models import NotificationRecipient

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("email")
class EmailStrategy(Strategy):
    async def notify(self, data: NotificationRecipient):
        print("Email notification")
