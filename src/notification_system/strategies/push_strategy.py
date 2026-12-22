import firebase_admin
from firebase_admin import credentials, messaging

from config import settings
from notification_system.models import NotificationRecipient
from notification_system.schemas import NotificationMetadataPush

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("push_notification")
class PushStrategy(Strategy):
    metadata_model = NotificationMetadataPush

    async def notify(self, data: NotificationRecipient):
        metadata = NotificationMetadataPush.model_validate_json(data.metadata_)
        message = messaging.Message(
            fid=data.destination,
            notification=messaging.Notification(
                title=data.notification.title,
                body=data.notification.content,
                image=metadata.image_url,
            ),
        )
        result = (
            await messaging.send_each_async([message], app=self._init_firebase())
        ).responses[0]
        if result.success:
            return
        if isinstance(result.exception, messaging.UnregisteredError):
            raise ValueError(  # noqa: TRY004
                f"Push token not registered: {data.destination}"
            ) from result.exception

        raise result.exception

    @staticmethod
    def _init_firebase() -> firebase_admin.App:
        try:
            return firebase_admin.get_app()
        except ValueError:
            return firebase_admin.initialize_app(
                credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            )
