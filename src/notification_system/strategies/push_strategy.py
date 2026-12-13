from notification_system.models import NotificationRecipient

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("push_notification")
class PushStrategy(Strategy):
    async def notify(self, data: NotificationRecipient):
        print("Push notification")
