from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List, Optional

class Settings(BaseSettings):
    """Provide application settings loaded from environment variables."""
    DATABASE_URL: str = Field(..., description="postgresql+psycopg2://user:pass@host:5432/dbname")
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    VERIFY_SECRET: str
    FRONTEND_URL: str = "http://localhost:8000"
    MAIL_USERNAME: Optional[str] = None
    MAIL_PASSWORD: Optional[str] = None
    MAIL_FROM: str = "no-reply@example.com"
    MAIL_PORT: int = 1025
    MAIL_SERVER: str = "mailhog"
    MAIL_STARTTLS: bool = False
    MAIL_SSL_TLS: bool = False
    REDIS_URL: str = "redis://redis:6379/0"
    CLOUDINARY_URL: Optional[str] = None
    CORS_ORIGINS: List[str] = ["*"]
    RATE_LIMIT_ME_PER_MINUTE: int = 10
    class Config:
        env_file = ".env"

settings = Settings()
