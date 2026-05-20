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
    """Barcha jadvallarni yaratish va migratsiyalarni bajarish"""
    from database.models import user, education, security_models, gamification
    from database.models import otp   # Web auth OTP table
    from database.models import games  # Mini games
    from sqlalchemy import text
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
        # Avtomatik migratsiyalar (agar eski DB bo'lsa, yangi ustunlarni qo'shish)
        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(256) DEFAULT NULL;"))
            print("Migration: password_hash column added to users table.")
        except Exception:
            # Ustun allaqachon mavjud bo'lsa yoki xatolik bo'lsa o'tkazib yuboramiz
            pass

        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN web_registered BOOLEAN DEFAULT FALSE;"))
            print("Migration: web_registered column added to users table.")
        except Exception:
            pass
