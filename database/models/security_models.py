"""
CyberMind Uz — Security Models
Xavfsizlik tekshiruv natijalari jadvallari
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    BigInteger, String, Integer, Boolean,
    DateTime, Text, ForeignKey, Float, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.base import Base


class PasswordCheck(Base):
    """Parol tekshiruv tarixi"""
    __tablename__ = "password_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    password_hash: Mapped[str] = mapped_column(String(256))  # Hashed, not plain!
    strength_score: Mapped[int] = mapped_column(Integer)      # 0-100
    entropy: Mapped[float] = mapped_column(Float)
    crack_time_display: Mapped[str] = mapped_column(String(64))
    issues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="password_checks")


class QRCheck(Base):
    """QR kod tekshiruv tarixi"""
    __tablename__ = "qr_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    decoded_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    qr_type: Mapped[str] = mapped_column(String(32), default="url")
    safety_status: Mapped[str] = mapped_column(String(16))  # safe/suspicious/dangerous
    trust_score: Mapped[int] = mapped_column(Integer, default=0)
    issues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class LinkCheck(Base):
    """Link tekshiruv tarixi"""
    __tablename__ = "link_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    url: Mapped[str] = mapped_column(Text)
    domain: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    safety_status: Mapped[str] = mapped_column(String(16))
    trust_score: Mapped[int] = mapped_column(Integer, default=0)
    has_https: Mapped[bool] = mapped_column(Boolean, default=False)
    is_phishing: Mapped[bool] = mapped_column(Boolean, default=False)
    issues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="link_checks")


class APKCheck(Base):
    """APK tekshiruv tarixi"""
    __tablename__ = "apk_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    file_name: Mapped[str] = mapped_column(String(256))
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    package_name: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    malware_probability: Mapped[int] = mapped_column(Integer, default=0)  # 0-100
    spyware_probability: Mapped[int] = mapped_column(Integer, default=0)
    dangerous_permissions: Mapped[int] = mapped_column(Integer, default=0)
    security_score: Mapped[int] = mapped_column(Integer, default=100)
    verdict: Mapped[str] = mapped_column(String(16), default="unknown")
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ScamDetection(Base):
    """Scam aniqlash tarixi"""
    __tablename__ = "scam_detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    text_snippet: Mapped[str] = mapped_column(Text)  # First 200 chars only
    scam_probability: Mapped[int] = mapped_column(Integer, default=0)  # 0-100
    verdict: Mapped[str] = mapped_column(String(16))  # legit/suspicious/scam
    tactics_found: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class PhishingLog(Base):
    """Phishing simulatsiya log"""
    __tablename__ = "phishing_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    scenario_id: Mapped[int] = mapped_column(Integer)
    scenario_type: Mapped[str] = mapped_column(String(64))
    user_fell_for_it: Mapped[bool] = mapped_column(Boolean, default=False)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)
    completed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
