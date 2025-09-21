from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType
from src.conf.config import settings

conf = ConnectionConfig(
    MAIL_USERNAME=settings.SMTP_USER or "",
    MAIL_PASSWORD=settings.SMTP_PASSWORD or "",
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.SMTP_PORT,
    MAIL_SERVER=settings.SMTP_HOST,
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True if (settings.SMTP_USER or settings.SMTP_PASSWORD) else False,
)

async def send_verify_email(to_email: str, link: str):
    message = MessageSchema(
        subject="Verify your email",
        recipients=[to_email],
        body=f"Verify: {link}",
        subtype=MessageType.plain,
    )
    fm = FastMail(conf)
    await fm.send_message(message)
