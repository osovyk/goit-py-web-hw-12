from fastapi import Depends, HTTPException, status, Header
from app.db.session import SessionLocal
from app.services.auth import get_current_user_cached
from app.models.user import User, RoleEnum

def get_db():
    """Yield a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(authorization: str | None = Header(default=None)) -> User:
    """Return the current verified user from Authorization header."""
    user = await get_current_user_cached(authorization=authorization)
    if not user.is_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email is not verified.")
    return user

def admin_required(user: User = Depends(get_current_user)) -> User:
    """Ensure the current user is an admin."""
    if user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Admins only.")
    return user
