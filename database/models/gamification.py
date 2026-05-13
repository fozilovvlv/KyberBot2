"""
CyberMind Uz — Gamification Models
XP, Levels, Achievements, Leaderboard
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    BigInteger, String, Integer, Boolean,
    DateTime, Text, ForeignKey, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.base import Base


class Achievement(Base):
    """Achievement catalog"""
    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)
    emoji: Mapped[str] = mapped_column(String(8), default="🏆")

    name_uz: Mapped[str] = mapped_column(String(128))
    name_ru: Mapped[str] = mapped_column(String(128))
    name_en: Mapped[str] = mapped_column(String(128))

    description_uz: Mapped[str] = mapped_column(Text)
    description_ru: Mapped[str] = mapped_column(Text)
    description_en: Mapped[str] = mapped_column(Text)

    xp_reward: Mapped[int] = mapped_column(Integer, default=50)
    rarity: Mapped[str] = mapped_column(String(16), default="common")  # common/rare/epic/legendary
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    earned_by: Mapped[List["UserAchievement"]] = relationship(back_populates="achievement")


class UserAchievement(Base):
    """Foydalanuvchi olgan achievementlar"""
    __tablename__ = "user_achievements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    achievement_id: Mapped[int] = mapped_column(Integer, ForeignKey("achievements.id"))
    earned_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="achievements")
    achievement: Mapped["Achievement"] = relationship(back_populates="earned_by")


class XPTransaction(Base):
    """XP kirim/chiqim logi"""
    __tablename__ = "xp_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    amount: Mapped[int] = mapped_column(Integer)  # + qo'shish, - ayirish
    reason: Mapped[str] = mapped_column(String(128))
    source: Mapped[str] = mapped_column(String(32))  # quiz/lesson/achievement/streak
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AdminUser(Base):
    """Admin foydalanuvchilar"""
    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    role: Mapped[str] = mapped_column(String(32), default="moderator")  # superadmin/admin/moderator
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class BroadcastMessage(Base):
    """Mass xabar tarixi"""
    __tablename__ = "broadcast_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    admin_id: Mapped[int] = mapped_column(BigInteger)
    message_uz: Mapped[str] = mapped_column(Text)
    message_ru: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    message_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    total_sent: Mapped[int] = mapped_column(Integer, default=0)
    total_failed: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(16), default="pending")
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
