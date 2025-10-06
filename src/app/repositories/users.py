from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User, RoleEnum
from app.core.security import get_password_hash

class UsersRepository:
    """Provide user persistence operations."""
    def create_user(self, db: Session, email: str, password: str, role: RoleEnum = RoleEnum.user) -> User:
        """Create and persist a new user."""
        user = User(email=email, password_hash=get_password_hash(password), role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def get_by_email(self, db: Session, email: str) -> User | None:
        """Return a user by email if exists."""
        return db.scalar(select(User).where(User.email == email))

    def verify_user(self, db: Session, user: User) -> User:
        """Mark a user as verified."""
        user.is_verified = True
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update_avatar(self, db: Session, user: User, avatar_url: str | None) -> User:
        """Update avatar URL for a user."""
        user.avatar_url = avatar_url
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User, RoleEnum
from app.core.security import get_password_hash

class UsersRepository:
    """Provide user persistence operations."""
    def create_user(self, db: Session, email: str, password: str, role: RoleEnum = RoleEnum.user) -> User:
        """Create and persist a new user."""
        user = User(email=email, password_hash=get_password_hash(password), role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def get_by_email(self, db: Session, email: str) -> User | None:
        """Return a user by email if exists."""
        return db.scalar(select(User).where(User.email == email))

    def verify_user(self, db: Session, user: User) -> User:
        """Mark a user as verified."""
        user.is_verified = True
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update_avatar(self, db: Session, user: User, avatar_url: str | None) -> User:
        """Update avatar URL for a user."""
        user.avatar_url = avatar_url
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
