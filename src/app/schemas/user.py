from pydantic import BaseModel, EmailStr, HttpUrl, Field
from enum import Enum

class RoleEnum(str, Enum):
    user = "user"
    admin = "admin"

class UserBase(BaseModel):
    """Provide base user fields."""
    email: EmailStr

class UserCreate(UserBase):
    """Represent user registration payload."""
    password: str

class UserOut(UserBase):
    """Represent public user data."""
    id: int
    is_verified: bool
    role: RoleEnum
    avatar_url: HttpUrl | None = None
    class Config:
        from_attributes = True

class UpdateAvatar(BaseModel):
    """Carry new avatar URL if using link."""
    avatar_url: HttpUrl | None = Field(default=None)
