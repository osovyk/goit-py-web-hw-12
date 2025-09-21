from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm
from src.database.db import get_db
from src.schemas import UserCreate, UserRead, Token
from src.services.users import svc_get_user_by_email, svc_create_user, svc_mark_verified
from src.security import get_password_hash, verify_password, create_access_token, create_email_token, decode_token
from src.mailer import send_verify_email
from src.conf.config import settings

router = APIRouter()

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    exists = await svc_get_user_by_email(db, payload.email)
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    user = await svc_create_user(db, payload.email, get_password_hash(payload.password))
    token = create_email_token(user.email)
    link = f"{settings.PROJECT_HOST}/api/auth/verify?token={token}"
    await send_verify_email(user.email, link)
    return user

@router.post("/login", response_model=Token, status_code=status.HTTP_201_CREATED)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await svc_get_user_by_email(db, form_data.username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    access_token = create_access_token({"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/verify")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    data = decode_token(token)
    if data.get("scope") != "email_verify":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token scope")
    email = data.get("sub")
    await svc_mark_verified(db, email)
    return {"detail": "Email verified"}
