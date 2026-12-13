from abc import ABC, abstractmethod

from notification_system.schemas import CreateNotificationRecipient


class Strategy(ABC):
    @abstractmethod
    def notify(self, data: CreateNotificationRecipient):
        pass
