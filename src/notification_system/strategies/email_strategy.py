from notification_system.schemas import CreateNotificationRecipient

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("email")
class EmailStrategy(Strategy):
    def notify(self, data: CreateNotificationRecipient):

        print("Email notification")
