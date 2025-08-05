from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


async def get_user_by_id(db: AsyncSession, user_id: int):
    user = await db.execute(select(User).where(User.id == user_id))
    return user.scalar_one_or_none()

async def get_user_by_phone_number(db: AsyncSession, phone_number: str):
    user = await db.execute(select(User).where(User.phone_number == phone_number))
    return user.scalar_one_or_none()