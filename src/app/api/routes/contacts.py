from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.contact import ContactCreate, ContactUpdate, ContactOut
from app.repositories.contacts import ContactsRepository
from app.models.user import User

router = APIRouter()

@router.post("", response_model=ContactOut, status_code=201)
def create_contact(payload: ContactCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Create a new contact for the current user."""
    repo = ContactsRepository()
    return repo.create(db, owner_id=user.id, **payload.model_dump())

@router.get("", response_model=List[ContactOut])
def list_contacts(db: Session = Depends(get_db), user: User = Depends(get_current_user), first_name: str | None = Query(None), last_name: str | None = Query(None), email: str | None = Query(None)):
    """List contacts with optional query filters."""
    repo = ContactsRepository()
    return repo.list(db, user.id, first_name, last_name, email)

@router.get("/{contact_id}", response_model=ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Return a contact by id."""
    repo = ContactsRepository()
    c = repo.get(db, user.id, contact_id)
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return c

@router.put("/{contact_id}", response_model=ContactOut)
def update_contact(contact_id: int, payload: ContactUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Update a contact by id."""
    repo = ContactsRepository()
    c = repo.get(db, user.id, contact_id)
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return repo.update(db, c, **payload.model_dump())

@router.delete("/{contact_id}", status_code=204)
def delete_contact(contact_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Delete a contact by id."""
    repo = ContactsRepository()
    c = repo.get(db, user.id, contact_id)
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found.")
    repo.delete(db, c)
    return

@router.get("/birthdays/next7", response_model=List[ContactOut])
def upcoming_birthdays(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """List contacts with birthdays in the next seven days."""
    repo = ContactsRepository()
    return repo.upcoming_birthdays(db, user.id, days_ahead=7)
