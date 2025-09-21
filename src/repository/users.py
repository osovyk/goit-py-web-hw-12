from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from src.database.models import User

async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalars().first()

async def create_user(db: AsyncSession, email: str, password_hash: str) -> User:
    user = User(email=email, password=password_hash)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def mark_verified(db: AsyncSession, email: str) -> None:
    await db.execute(update(User).where(User.email == email).values(is_verified=True))
    await db.commit()

async def update_avatar(db: AsyncSession, user_id: int, url: str) -> User | None:
    await db.execute(update(User).where(User.id == user_id).values(avatar_url=url))
    await db.commit()
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalars().first()
