from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    """Represent an auth token pair."""
    access_token: str
    token_type: str = "bearer"
    refresh_token: str | None = None

class LoginRequest(BaseModel):
    """Carry login credentials."""
    email: EmailStr
    password: str

class RequestEmail(BaseModel):
    """Carry a single email address."""
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    """Carry reset token and new password."""
    token: str
    new_password: str
