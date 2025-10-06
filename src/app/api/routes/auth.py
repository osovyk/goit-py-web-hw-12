from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from slowapi.util import get_remote_address
from slowapi import Limiter
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.repositories.users import UsersRepository
from app.schemas.user import UserCreate, UserOut
from app.schemas.auth import LoginRequest, Token, RequestEmail, ResetPasswordRequest
from app.core.security import create_access_token, create_refresh_token
from app.services.email import send_verification_email, send_password_reset_email
from app.services.auth import authenticate_user_by_email, get_user_by_token_for_verify, reset_password_with_token, get_current_user_cached

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Register a new user and send verification email."""
    repo = UsersRepository()
    existing = repo.get_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists.")
    user = repo.create_user(db, email=payload.email, password=payload.password)
    send_verification_email(user.email)
    return user

@router.post("/login", response_model=Token, status_code=201)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate a user and return tokens."""
    user = authenticate_user_by_email(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")
    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    return Token(access_token=access, refresh_token=refresh)

@router.get("/verify")
def verify_email(token: str, db: Session = Depends(get_db)):
    """Verify email using a signed token."""
    user = get_user_by_token_for_verify(db, token)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired token.")
    repo = UsersRepository()
    repo.verify_user(db, user)
    return {"message": "Email verified successfully."}

@router.post("/resend-verify")
def resend_verify(body: RequestEmail):
    """Resend email verification link if user exists."""
    send_verification_email(body.email)
    return {"message": "Verification email sent if user exists."}

@router.post("/request-reset")
def request_reset(body: RequestEmail):
    """Send password reset link if user exists."""
    send_password_reset_email(body.email)
    return {"message": "Password reset email sent if user exists."}

@router.post("/reset-password")
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset password using a valid token."""
    ok = reset_password_with_token(db, body.token, body.new_password)
    if not ok:
        raise HTTPException(status_code=400, detail="Invalid or expired token.")
    return {"message": "Password updated."}

@router.get("/me")
@limiter.limit("10/minute")
async def me(request: Request, authorization: str | None = Header(default=None)):
    """Return current user data."""
    user = await get_current_user_cached(authorization=authorization)
    return {"id": user.id, "email": user.email, "is_verified": user.is_verified, "role": user.role, "avatar_url": user.avatar_url}
