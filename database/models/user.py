"""
CyberMind Uz — User Models
Foydalanuvchi jadvallar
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


class User(Base):
    """Asosiy foydalanuvchi jadvali"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)  # Telegram ID
    username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    first_name: Mapped[str] = mapped_column(String(128))
    last_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    language: Mapped[str] = mapped_column(String(8), default="uz")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    # Web auth
    password_hash: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    web_registered: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    last_active: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    settings: Mapped[Optional["UserSettings"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    xp_record: Mapped[Optional["UserXP"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    achievements: Mapped[List["UserAchievement"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    quiz_results: Mapped[List["QuizResult"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    password_checks: Mapped[List["PasswordCheck"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    link_checks: Mapped[List["LinkCheck"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    game_scores: Mapped[List["GameScore"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    game_stats: Mapped[Optional["UserGameStats"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username}>"

    @property
    def full_name(self) -> str:
        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name

    @property
    def mention(self) -> str:
        if self.username:
            return f"@{self.username}"
        return self.full_name


class UserSettings(Base):
    """Foydalanuvchi sozlamalari"""
    __tablename__ = "user_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True)
    notifications_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    daily_reminder: Mapped[bool] = mapped_column(Boolean, default=True)
    show_in_leaderboard: Mapped[bool] = mapped_column(Boolean, default=True)
    quiz_difficulty: Mapped[str] = mapped_column(String(16), default="adaptive")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="settings")


class UserXP(Base):
    """Foydalanuvchi XP va darajasi"""
    __tablename__ = "user_xp"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True)
    total_xp: Mapped[int] = mapped_column(Integer, default=0)
    level: Mapped[int] = mapped_column(Integer, default=1)
    current_streak: Mapped[int] = mapped_column(Integer, default=0)
    max_streak: Mapped[int] = mapped_column(Integer, default=0)
    last_activity_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    quizzes_completed: Mapped[int] = mapped_column(Integer, default=0)
    lessons_completed: Mapped[int] = mapped_column(Integer, default=0)
    perfect_scores: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="xp_record")
