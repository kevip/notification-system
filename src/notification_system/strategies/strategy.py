from abc import ABC, abstractmethod

from notification_system.models import NotificationRecipient


class Strategy(ABC):
    @abstractmethod
    async def notify(self, data: NotificationRecipient) -> None:
        pass
