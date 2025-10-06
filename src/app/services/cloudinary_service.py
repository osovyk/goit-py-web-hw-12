import cloudinary
import cloudinary.uploader
from app.core.config import settings
from fastapi import UploadFile

def _configure():
    """Configure Cloudinary client from environment."""
    if settings.CLOUDINARY_URL:
        cloudinary.config(cloudinary_url=settings.CLOUDINARY_URL)

def upload_avatar_to_cloudinary(file: UploadFile) -> str:
    """Upload an image to Cloudinary and return URL."""
    _configure()
    data = file.file.read()
    res = cloudinary.uploader.upload(data, folder="avatars", resource_type="image")
    return res["secure_url"]
