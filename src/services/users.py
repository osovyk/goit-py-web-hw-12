from sqlalchemy.ext.asyncio import AsyncSession
from src.repository.users import get_user_by_email, create_user, mark_verified, update_avatar

async def svc_get_user_by_email(db: AsyncSession, email: str):
    return await get_user_by_email(db, email)

async def svc_create_user(db: AsyncSession, email: str, password_hash: str):
    return await create_user(db, email, password_hash)

async def svc_mark_verified(db: AsyncSession, email: str):
    await mark_verified(db, email)

async def svc_update_avatar(db: AsyncSession, user_id: int, url: str):
    return await update_avatar(db, user_id, url)
