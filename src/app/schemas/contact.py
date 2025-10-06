from pydantic import BaseModel, EmailStr
from datetime import date

class ContactBase(BaseModel):
    """Provide base contact fields."""
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    birthday: date | None = None
    extra: str | None = None

class ContactCreate(ContactBase):
    """Represent payload for creating a contact."""
    pass

class ContactUpdate(BaseModel):
    """Represent payload for updating a contact."""
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    birthday: date | None = None
    extra: str | None = None

class ContactOut(ContactBase):
    """Represent public contact data."""
    id: int
    class Config:
        from_attributes = True
