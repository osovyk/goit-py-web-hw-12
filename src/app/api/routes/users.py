from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.repositories.users import UsersRepository
from app.services.cloudinary_service import upload_avatar_to_cloudinary

router = APIRouter()

@router.post("/avatar")
async def update_avatar(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Upload a new avatar and update user profile."""
    url = upload_avatar_to_cloudinary(file)
    repo = UsersRepository()
    repo.update_avatar(db, user, url)
    return {"avatar_url": url}
