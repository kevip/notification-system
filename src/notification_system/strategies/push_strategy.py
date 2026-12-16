import firebase_admin
from firebase_admin import credentials, messaging

from config import settings
from notification_system.models import NotificationRecipient
from notification_system.schemas import NotificationMetadataPush

from .registry import register_strategy
from .strategy import Strategy

firebase_admin.initialize_app(credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH))


@register_strategy("push_notification")
class PushStrategy(Strategy):
    async def notify(self, data: NotificationRecipient):
        metadata = NotificationMetadataPush.model_validate_json(data.metadata_)
        message = messaging.Message(
            fid=data.destination,
            notification=messaging.Notification(
                title=metadata.title, body=metadata.message, image=metadata.image_url
            ),
        )
        result = (await messaging.send_each_async([message])).responses[0]
        if result.success:
            return
        if isinstance(result.exception, messaging.UnregisteredError):
            raise ValueError(f"Push token not registered: {data.destination}") from result.exception  # noqa: TRY004

        raise result.exception
