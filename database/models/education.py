"""
CyberMind Uz — Education Models
Quiz, Savol, Dars, Progress jadvallari
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    BigInteger, String, Integer, Boolean,
    DateTime, Text, ForeignKey, Float, func, JSON
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.base import Base


class Quiz(Base):
    """Quiz jadvali"""
    __tablename__ = "quizzes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title_uz: Mapped[str] = mapped_column(String(256))
    title_ru: Mapped[str] = mapped_column(String(256))
    title_en: Mapped[str] = mapped_column(String(256))
    topic: Mapped[str] = mapped_column(String(64))  # phishing, password, malware...
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")  # easy/medium/hard
    emoji: Mapped[str] = mapped_column(String(8), default="📝")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    questions: Mapped[List["Question"]] = relationship(back_populates="quiz")
    results: Mapped[List["QuizResult"]] = relationship(back_populates="quiz")


class Question(Base):
    """Savol jadvali — 1000+ savol"""
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("quizzes.id"), nullable=True
    )
    topic: Mapped[str] = mapped_column(String(64))
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")

    # Ko'p tilli savollar
    question_uz: Mapped[str] = mapped_column(Text)
    question_ru: Mapped[str] = mapped_column(Text)
    question_en: Mapped[str] = mapped_column(Text)

    # Javob variantlari (JSON array)
    options_uz: Mapped[list] = mapped_column(JSON)
    options_ru: Mapped[list] = mapped_column(JSON)
    options_en: Mapped[list] = mapped_column(JSON)

    correct_answer: Mapped[int] = mapped_column(Integer)  # 0-3 indeks

    # Tushuntirish
    explanation_uz: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    explanation_ru: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    explanation_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    times_shown: Mapped[int] = mapped_column(Integer, default=0)
    times_correct: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    quiz: Mapped[Optional["Quiz"]] = relationship(back_populates="questions")

    @property
    def success_rate(self) -> float:
        if self.times_shown == 0:
            return 0.0
        return self.times_correct / self.times_shown * 100


class QuizResult(Base):
    """Quiz natijasi jadvali"""
    __tablename__ = "quiz_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    quiz_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("quizzes.id"), nullable=True
    )
    topic: Mapped[str] = mapped_column(String(64))
    score: Mapped[int] = mapped_column(Integer)
    total_questions: Mapped[int] = mapped_column(Integer)
    correct_answers: Mapped[int] = mapped_column(Integer)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0)
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")
    completed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="quiz_results")
    quiz: Mapped[Optional["Quiz"]] = relationship(back_populates="results")


class Lesson(Base):
    """Dars jadvali"""
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic: Mapped[str] = mapped_column(String(64))
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    emoji: Mapped[str] = mapped_column(String(8), default="📚")
    difficulty: Mapped[str] = mapped_column(String(16), default="beginner")

    title_uz: Mapped[str] = mapped_column(String(256))
    title_ru: Mapped[str] = mapped_column(String(256))
    title_en: Mapped[str] = mapped_column(String(256))

    content_uz: Mapped[str] = mapped_column(Text)
    content_ru: Mapped[str] = mapped_column(Text)
    content_en: Mapped[str] = mapped_column(Text)

    xp_reward: Mapped[int] = mapped_column(Integer, default=20)
    read_time_minutes: Mapped[int] = mapped_column(Integer, default=5)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    progress: Mapped[List["LessonProgress"]] = relationship(back_populates="lesson")


class LessonProgress(Base):
    """Foydalanuvchi dars progressi"""
    __tablename__ = "lesson_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey("lessons.id"))
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    lesson: Mapped["Lesson"] = relationship(back_populates="progress")
