from fastapi import APIRouter, Depends, UploadFile, HTTPException, status
from fastapi_limiter.depends import RateLimiter
from sqlalchemy.ext.asyncio import AsyncSession
import cloudinary
import cloudinary.uploader
from src.dependencies import get_current_user
from src.database.db import get_db
from src.database.models import User
from src.schemas import UserRead
from src.services.users import svc_update_avatar
from src.conf.config import settings

router = APIRouter()

@router.get("/me", response_model=UserRead, dependencies=[Depends(RateLimiter(times=5, seconds=60))])
async def me(user: User = Depends(get_current_user)):
    return user

@router.post("/avatar", response_model=UserRead)
async def update_avatar(file: UploadFile, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    if not settings.CLOUDINARY_CLOUD_NAME or not settings.CLOUDINARY_API_KEY or not settings.CLOUDINARY_API_SECRET:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Cloudinary not configured")
    cloudinary.config(cloud_name=settings.CLOUDINARY_CLOUD_NAME, api_key=settings.CLOUDINARY_API_KEY, api_secret=settings.CLOUDINARY_API_SECRET)
    res = cloudinary.uploader.upload(file.file, folder="avatars", public_id=f"user_{user.id}", overwrite=True)
    url = res.get("secure_url")
    updated = await svc_update_avatar(db, user.id, url)
    return updated
