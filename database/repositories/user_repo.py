"""
CyberMind Uz — User Repository
DB bilan ishlash uchun clean repository pattern
"""
from __future__ import annotations
from typing import Optional, List, Tuple
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.user import User, UserSettings, UserXP
from database.models.gamification import XPTransaction
from datetime import datetime, date


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: int, first_name: str,
                     username: Optional[str] = None,
                     last_name: Optional[str] = None,
                     language: str = "uz") -> User:
        user = User(
            id=user_id,
            first_name=first_name,
            username=username,
            last_name=last_name,
            language=language,
        )
        self.session.add(user)

        # Default settings
        settings = UserSettings(user_id=user_id)
        self.session.add(settings)

        # XP record
        xp = UserXP(user_id=user_id)
        self.session.add(xp)

        await self.session.flush()
        return user

    async def get_or_create(self, user_id: int, first_name: str,
                             username: Optional[str] = None,
                             last_name: Optional[str] = None) -> Tuple[User, bool]:
        user = await self.get_by_id(user_id)
        if user:
            # Last active yangilash
            user.last_active = datetime.utcnow()
            if first_name:
                user.first_name = first_name
            if username:
                user.username = username
            return user, False
        user = await self.create(user_id, first_name, username, last_name)
        return user, True

    async def update_language(self, user_id: int, language: str):
        user = await self.get_by_id(user_id)
        if user:
            user.language = language

    async def get_language(self, user_id: int) -> str:
        user = await self.get_by_id(user_id)
        return user.language if user else "uz"

    async def get_all_active(self) -> List[User]:
        result = await self.session.execute(select(User).where(User.is_active == True))
        return result.scalars().all()  # Returns list of active User ORM objects

    async def get_xp(self, user_id: int) -> Optional[UserXP]:
        result = await self.session.execute(
            select(UserXP).where(UserXP.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def add_xp(self, user_id: int, amount: int,
                     reason: str, source: str) -> int:
        """XP qo'shish va yangi jami qaytarish"""
        xp_record = await self.get_xp(user_id)
        if not xp_record:
            xp_record = UserXP(user_id=user_id)
            self.session.add(xp_record)

        xp_record.total_xp += amount

        # Transaction log
        tx = XPTransaction(
            user_id=user_id,
            amount=amount,
            reason=reason,
            source=source,
        )
        self.session.add(tx)
        await self.session.flush()
        return xp_record.total_xp

    async def update_streak(self, user_id: int):
        """Streak yangilash"""
        xp = await self.get_xp(user_id)
        if not xp:
            return

        today = date.today()
        if xp.last_activity_date:
            last_date = xp.last_activity_date.date()
            diff = (today - last_date).days
            if diff == 1:
                xp.current_streak += 1
            elif diff > 1:
                xp.current_streak = 1
        else:
            xp.current_streak = 1

        if xp.current_streak > xp.max_streak:
            xp.max_streak = xp.current_streak

        xp.last_activity_date = datetime.utcnow()

    async def get_total_users(self) -> int:
        result = await self.session.execute(
            select(func.count(User.id))
        )
        return result.scalar() or 0

    async def get_leaderboard(self, limit: int = 10) -> List:
        result = await self.session.execute(
            select(User, UserXP)
            .join(UserXP, User.id == UserXP.user_id)
            .where(User.is_active == True)
            .order_by(UserXP.total_xp.desc())
            .limit(limit)
        )
        return result.all()

    async def get_user_rank(self, user_id: int) -> int:
        """Foydalanuvchi reyting o'rnini aniqlash"""
        xp_record = await self.get_xp(user_id)
        if not xp_record:
            return 0
        result = await self.session.execute(
            select(func.count(UserXP.user_id))
            .where(UserXP.total_xp > xp_record.total_xp)
        )
        rank = result.scalar() or 0
        return rank + 1
