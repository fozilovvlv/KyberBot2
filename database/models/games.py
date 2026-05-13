"""
CyberMind Uz — Mini Games Database Models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database.base import Base


class GameScore(Base):
    __tablename__ = "game_scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    game_id = Column(String(50), nullable=False)        # 'password', 'phishing', 'quiz_blitz', 'cipher', 'defense'
    score = Column(Integer, default=0)
    best_score = Column(Integer, default=0)
    xp_earned = Column(Integer, default=0)
    played_at = Column(DateTime, default=datetime.utcnow)
    duration_seconds = Column(Integer, default=0)       # O'yin davomiyligi
    level_reached = Column(Integer, default=1)

    user = relationship("User", back_populates="game_scores")


class UserGameStats(Base):
    __tablename__ = "user_game_stats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    total_games_played = Column(Integer, default=0)
    total_xp_from_games = Column(Integer, default=0)
    best_game_id = Column(String(50), nullable=True)
    password_best = Column(Integer, default=0)
    phishing_best = Column(Integer, default=0)
    quiz_blitz_best = Column(Integer, default=0)
    cipher_best = Column(Integer, default=0)
    defense_best = Column(Integer, default=0)

    user = relationship("User", back_populates="game_stats")
