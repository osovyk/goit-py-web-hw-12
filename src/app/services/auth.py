from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import SessionLocal
from app.repositories.users import UsersRepository
from app.core.security import verify_password, get_password_hash, decode_token
from app.services.redis_cache import get_redis

def get_db():
    """Yield a database session for service layer."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _serializer() -> URLSafeTimedSerializer:
    """Return a serializer for email tokens."""
    return URLSafeTimedSerializer(settings.VERIFY_SECRET)

def generate_email_token(email: str, purpose: str) -> str:
    """Generate a signed token for a given purpose."""
    return _serializer().dumps({"email": email, "purpose": purpose})

def loads_email_token(token: str, max_age: int = 3600) -> dict | None:
    """Load and validate a signed email token."""
    try:
        return _serializer().loads(token, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None

def authenticate_user_by_email(db: Session, email: str, password: str):
    """Authenticate a user by email and password."""
    repo = UsersRepository()
    user = repo.get_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

def get_user_by_token_for_verify(db: Session, token: str):
    """Return a user by verification token."""
    data = loads_email_token(token, max_age=60 * 60 * 24)
    if not data or data.get("purpose") != "verify":
        return None
    repo = UsersRepository()
    return repo.get_by_email(db, data.get("email"))

def reset_password_with_token(db: Session, token: str, new_password: str) -> bool:
    """Reset a user password using a token."""
    data = loads_email_token(token, max_age=60 * 30)
    if not data or data.get("purpose") != "reset":
        return False
    repo = UsersRepository()
    user = repo.get_by_email(db, data.get("email"))
    if not user:
        return False
    user.password_hash = get_password_hash(new_password)
    db.add(user)
    db.commit()
    return True

async def get_current_user_cached(authorization: str | None = None, db: Session | None = None):
    """Resolve current user from JWT and Redis cache."""
    from app.models.user import User
    from app.repositories.users import UsersRepository
    if db is None:
        db = next(get_db())
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated.")
    token = authorization.split()[1]
    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token.")
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type.")
    user_id = payload.get("sub")
    r = get_redis()
    cache_key = f"user:{user_id}"
    data = await r.hgetall(cache_key)
    if data:
        user = User(id=int(user_id), email=(data.get(b"email", b"").decode()), is_verified=(data.get(b"is_verified", b"0").decode() == "1"), role=(data.get(b"role", b"user").decode()), avatar_url=(data.get(b"avatar_url", b"").decode() or None))
        return user
    repo = UsersRepository()
    user = db.get(User, int(user_id))
    if not user:
        raise HTTPException(status_code=401, detail="User not found.")
    await r.hset(cache_key, mapping={"email": user.email, "is_verified": "1" if user.is_verified else "0", "role": user.role.value, "avatar_url": user.avatar_url or ""})
    await r.expire(cache_key, 60 * 30)
    return user
