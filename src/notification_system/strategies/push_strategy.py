from .registry import register_strategy
from .strategy import Strategy


@register_strategy("push_notification")
class PushStrategy(Strategy):
    def notify(self):
        print("Push notification")
