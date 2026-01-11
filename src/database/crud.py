"""
CRUD operations for database.
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.sql import func
from typing import List, Dict, Optional
import structlog

from src.database.models import Base, User, Reading
from src.config import settings

logger = structlog.get_logger()

# Database setup
DATABASE_URL = "sqlite+aiosqlite:///./data/lumina.db"
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("database_initialized")


async def get_session() -> AsyncSession:
    """Get database session."""
    async with AsyncSessionLocal() as session:
        yield session


async def get_or_create_user(telegram_id: int, username: str = None) -> Dict:
    """
    Get existing user or create new one.
    Returns dict with user data and is_new flag.
    """
    async with AsyncSessionLocal() as session:
        # Try to find existing user
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            # Update last active
            user.last_active = func.now()
            await session.commit()
            return {
                "id": user.id,
                "telegram_id": user.telegram_id,
                "username": user.username,
                "is_premium": user.is_premium,
                "readings_count": user.readings_count,
                "readings_limit": user.readings_limit,
                "is_new": False
            }
        
        # Create new user
        new_user = User(
            telegram_id=telegram_id,
            username=username,
            is_premium=False,
            readings_count=0,
            readings_limit=10
        )
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        
        logger.info("user_created", telegram_id=telegram_id)
        
        return {
            "id": new_user.id,
            "telegram_id": new_user.telegram_id,
            "username": new_user.username,
            "is_premium": new_user.is_premium,
            "readings_count": new_user.readings_count,
            "readings_limit": new_user.readings_limit,
            "is_new": True
        }


async def get_user_profile(telegram_id: int) -> Optional[Dict]:
    """Get user profile data."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        return {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "username": user.username,
            "is_premium": user.is_premium,
            "readings_count": user.readings_count,
            "readings_limit": user.readings_limit
        }


async def increment_reading_count(telegram_id: int):
    """Increment user's reading count."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            user.readings_count += 1
            await session.commit()


async def save_reading_to_db(user_id: int, spread_type: str, cards: List[str], interpretation: str, question: str = ""):
    """Save reading to database."""
    async with AsyncSessionLocal() as session:
        reading = Reading(
            user_id=user_id,
            spread_type=spread_type,
            question=question,
            cards=cards,
            interpretation=interpretation
        )
        session.add(reading)
        await session.commit()
        logger.info("reading_saved", user_id=user_id, spread=spread_type)


async def get_all_user_ids() -> List[int]:
    """Get all user telegram IDs for broadcast."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User.telegram_id))
        return [row[0] for row in result.all()]
