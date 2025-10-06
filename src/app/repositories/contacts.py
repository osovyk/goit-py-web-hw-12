from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from datetime import date, timedelta
from app.models.contact import Contact

class ContactsRepository:
    """Provide contact persistence operations."""
    def create(self, db: Session, owner_id: int, **data) -> Contact:
        """Create and persist a new contact."""
        c = Contact(owner_id=owner_id, **data)
        db.add(c)
        db.commit()
        db.refresh(c)
        return c

    def list(self, db: Session, owner_id: int, first_name: str | None, last_name: str | None, email: str | None):
        """List contacts filtered by optional fields."""
        stmt = select(Contact).where(Contact.owner_id == owner_id)
        if first_name:
            stmt = stmt.where(Contact.first_name.ilike(f"%{first_name}%"))
        if last_name:
            stmt = stmt.where(Contact.last_name.ilike(f"%{last_name}%"))
        if email:
            stmt = stmt.where(Contact.email.ilike(f"%{email}%"))
        return list(db.scalars(stmt))

    def get(self, db: Session, owner_id: int, contact_id: int) -> Contact | None:
        """Return a contact by id for an owner."""
        return db.scalar(select(Contact).where(and_(Contact.owner_id == owner_id, Contact.id == contact_id)))

    def update(self, db: Session, contact: Contact, **data) -> Contact:
        """Update fields of an existing contact."""
        for k, v in data.items():
            if v is not None:
                setattr(contact, k, v)
        db.add(contact)
        db.commit()
        db.refresh(contact)
        return contact

    def delete(self, db: Session, contact: Contact):
        """Delete a contact entity."""
        db.delete(contact)
        db.commit()

    def upcoming_birthdays(self, db: Session, owner_id: int, days_ahead: int = 7):
        """Return contacts with birthdays within given days ahead."""
        today = date.today()
        end = today + timedelta(days=days_ahead)
        contacts = list(db.scalars(select(Contact).where(Contact.owner_id == owner_id)))
        res = []
        for c in contacts:
            if not c.birthday:
                continue
            by = c.birthday.replace(year=today.year)
            if today <= by <= end:
                res.append(c)
                continue
            if end.year > today.year:
                by_next = c.birthday.replace(year=today.year + 1)
                if by >= today or by_next <= end:
                    res.append(c)
        return res
