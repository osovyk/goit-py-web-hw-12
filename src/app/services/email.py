import asyncio
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from app.core.config import settings
from app.services.auth import generate_email_token
from app.repositories.users import UsersRepository
from app.db.session import SessionLocal

conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME or "",
    MAIL_PASSWORD=settings.MAIL_PASSWORD or "",
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=bool(settings.MAIL_USERNAME and settings.MAIL_PASSWORD),
    VALIDATE_CERTS=False,
    SUPPRESS_SEND=not bool(settings.MAIL_USERNAME and settings.MAIL_PASSWORD),
)

async def _send_async(message: MessageSchema):
    """Send email asynchronously if enabled."""
    if getattr(conf, "SUPPRESS_SEND", False):
        return
    fm = FastMail(conf)
    await fm.send_message(message)

def _fire_and_forget(message: MessageSchema):
    """Dispatch email send without warnings."""
    if getattr(conf, "SUPPRESS_SEND", False):
        return
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_async(message))
    except RuntimeError:
        asyncio.run(_send_async(message))

def send_verification_email(email: str):
    """Send an email verification link."""
    token = generate_email_token(email, "verify")
    link = f"{settings.FRONTEND_URL}/verify?token={token}"
    message = MessageSchema(subject="Verify your email", recipients=[email], body=f"<p>Click <a href='{link}'>here</a> to verify.</p>", subtype="html")
    _fire_and_forget(message)

def send_password_reset_email(email: str):
    """Send a password reset link if user exists."""
    with SessionLocal() as db:
        repo = UsersRepository()
        user = repo.get_by_email(db, email)
        if not user:
            return
    token = generate_email_token(email, "reset")
    link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    message = MessageSchema(subject="Reset your password", recipients=[email], body=f"<p>Reset via <a href='{link}'>this link</a>.</p>", subtype="html")
    _fire_and_forget(message)
