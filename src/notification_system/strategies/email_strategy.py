from pathlib import Path

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

from config import settings
from notification_system.models import NotificationRecipient
from notification_system.schemas import NotificationMetadataEmail

from .registry import register_strategy
from .strategy import Strategy

TEMPLATES = Path(__file__).parent.parent / "templates"


@register_strategy("email")
class EmailStrategy(Strategy):
    metadata_model = NotificationMetadataEmail

    async def notify(self, data: NotificationRecipient):
        conf = ConnectionConfig(
            MAIL_USERNAME=settings.MAIL_USERNAME,
            MAIL_PASSWORD=settings.MAIL_PASSWORD,
            MAIL_FROM=settings.MAIL_FROM,
            MAIL_PORT=587,
            MAIL_SERVER=settings.MAIL_SERVER,
            MAIL_FROM_NAME=settings.MAIL_FROM_NAME,
            MAIL_STARTTLS=True,
            MAIL_SSL_TLS=False,
            USE_CREDENTIALS=True,
            VALIDATE_CERTS=True,
            TEMPLATE_FOLDER=TEMPLATES,
        )
        metadata = NotificationMetadataEmail.model_validate_json(data.metadata_)
        message = MessageSchema(
            subject=metadata.subject,
            recipients=[data.destination],
            template_body={
                "title": data.notification.title,
                "content": data.notification.content,
                "recipient_name": metadata.recipient_name,
            },
            subtype=MessageType.html,
        )
        fm = FastMail(conf)
        await fm.send_message(message, template_name="notification.html")
