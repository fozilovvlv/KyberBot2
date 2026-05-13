"""
CyberMind Uz — OTP Code Model
Web auth uchun vaqtinchalik tasdiqlash kodlari
"""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from database.base import Base


class OTPCode(Base):
    __tablename__ = "otp_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), nullable=False, index=True)
    code = Column(String(6), nullable=False)
    purpose = Column(String(20), default="register")   # register | reset
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def is_valid(self) -> bool:
        return not self.used and datetime.utcnow() < self.expires_at

    def __repr__(self) -> str:
        return f"<OTPCode username={self.username} used={self.used}>"
