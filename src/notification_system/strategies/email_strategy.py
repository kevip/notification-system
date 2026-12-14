from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

from config import settings
from notification_system.models import NotificationRecipient

from .registry import register_strategy
from .strategy import Strategy


@register_strategy("email")
class EmailStrategy(Strategy):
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
        )
        html = """
        <h1>email title !</h1><br><br><p>Hello we just want to announce that this is a testing email from my new notifications project</p>
        """
        message = MessageSchema(
            subject="Dubject 1",
            recipients=[data.destination],
            body=html,
            subtype=MessageType.html,
        )
        fm = FastMail(conf)
        await fm.send_message(message)

        
