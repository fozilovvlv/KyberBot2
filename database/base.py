"""
CyberMind Uz — Database Base Configuration
SQLAlchemy async engine setup
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot.config import config


class Base(DeclarativeBase):
    pass


# Async engine
engine = create_async_engine(
    config.database_url,
    echo=config.debug,
    pool_pre_ping=True,
    pool_recycle=300,
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """Dependency injection uchun DB session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Barcha jadvallarni yaratish"""
    from database.models import user, education, security_models, gamification
    from database.models import otp   # Web auth OTP table
    from database.models import games  # Mini games
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
