from abc import ABC, abstractmethod

from notification_system.models import NotificationRecipient
from notification_system.schemas import NotificationMetadata


class Strategy(ABC):
    metadata_model: type[NotificationMetadata]

    @abstractmethod
    async def notify(self, data: NotificationRecipient) -> None:
        pass
