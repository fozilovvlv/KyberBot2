"""
CyberMind Uz — Web Auth API Router
Login, Register, OTP, JWT, Reset Password endpoints
"""
from __future__ import annotations
import secrets
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from jose import jwt, JWTError

from database.base import AsyncSessionLocal
from database.models.user import User
from database.models.otp import OTPCode
from bot.config import config

router = APIRouter(prefix="/api/auth", tags=["auth"])
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ── Pydantic schemas ──────────────────────────────────────

class RequestOTPIn(BaseModel):
    username: str
    purpose: str = "register"   # register | reset

class VerifyOTPIn(BaseModel):
    username: str
    code: str

class SetPasswordIn(BaseModel):
    username: str
    code: str
    password: str

class ResetPasswordIn(BaseModel):
    username: str
    code: str
    new_password: str

class LoginIn(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# ── Helpers ──────────────────────────────────────────────

def make_jwt(user_id: int, username: str) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": datetime.utcnow() + timedelta(minutes=config.jwt_expire_minutes),
    }
    return jwt.encode(payload, config.jwt_secret, algorithm=config.jwt_algorithm)

def verify_jwt(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, config.jwt_secret, algorithms=[config.jwt_algorithm])
    except JWTError:
        return None

def clean_username(username: str) -> str:
    return username.lstrip("@").strip().lower()

async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

async def get_current_user(
    authorization: str = Header(...),
    session: AsyncSession = Depends(get_session),
) -> User:
    token = authorization.replace("Bearer ", "").replace("bearer ", "")
    payload = verify_jwt(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token noto'g'ri yoki muddati o'tgan")
    result = await session.execute(
        select(User).where(User.id == int(payload["sub"]))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    if user.is_banned:
        raise HTTPException(status_code=403, detail="Akkaunt bloklangan")
    return user

# ── Bot OTP yuborish ─────────────────────────────────────

async def _send_otp_via_bot(chat_id: int, code: str, lang: str = "uz", purpose: str = "register") -> None:
    """Bot orqali OTP yuborish"""
    try:
        from aiogram import Bot
        bot = Bot(token=config.bot_token)

        if purpose == "reset":
            messages = {
                "uz": f"🔑 <b>Parolni tiklash</b>\n\nTasdiqlash kodi:\n\n<code>{code}</code>\n\n⏰ 10 daqiqa ichida amal qiladi.\n⚠️ Kodni hech kimga bermang!",
                "ru": f"🔑 <b>Восстановление пароля</b>\n\nКод подтверждения:\n\n<code>{code}</code>\n\n⏰ Действует 10 минут.\n⚠️ Не сообщайте никому!",
                "en": f"🔑 <b>Password Reset</b>\n\nVerification code:\n\n<code>{code}</code>\n\n⏰ Valid for 10 minutes.\n⚠️ Do not share with anyone!",
            }
        else:
            messages = {
                "uz": f"🔐 <b>CyberMind Uz</b> — Ro'yxatdan o'tish\n\nTasdiqlash kodi:\n\n<code>{code}</code>\n\n⏰ 10 daqiqa ichida amal qiladi.\n⚠️ Kodni hech kimga bermang!",
                "ru": f"🔐 <b>CyberMind Uz</b> — Регистрация\n\nКод подтверждения:\n\n<code>{code}</code>\n\n⏰ Действует 10 минут.\n⚠️ Не сообщайте никому!",
                "en": f"🔐 <b>CyberMind Uz</b> — Registration\n\nVerification code:\n\n<code>{code}</code>\n\n⏰ Valid for 10 minutes.\n⚠️ Do not share with anyone!",
            }

        text = messages.get(lang, messages["uz"])
        await bot.send_message(chat_id, text, parse_mode="HTML")
        await bot.session.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bot xato: {e}")

# ── Endpoints ─────────────────────────────────────────────

@router.post("/request-otp")
async def request_otp(
    body: RequestOTPIn,
    session: AsyncSession = Depends(get_session),
):
    """Telegram username bo'yicha OTP yuborish"""
    username = clean_username(body.username)

    result = await session.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "USER_NOT_FOUND",
                "message": "Bu username topilmadi. Avval @CyberMindUzBot da /start bosing.",
            }
        )

    if body.purpose == "reset" and not user.web_registered:
        raise HTTPException(
            status_code=400,
            detail={"code": "NOT_REGISTERED", "message": "Avval ro'yxatdan o'ting."}
        )

    # Eski OTP larni bekor qilish
    old_otps = await session.execute(
        select(OTPCode).where(
            OTPCode.username == username,
            OTPCode.used == False,
        )
    )
    for otp in old_otps.scalars():
        otp.used = True

    # Yangi OTP yaratish
    code = str(secrets.randbelow(900000) + 100000)
    otp = OTPCode(
        username=username,
        code=code,
        purpose=body.purpose,
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    )
    session.add(otp)
    await session.commit()

    # Bot orqali yuborish
    await _send_otp_via_bot(user.id, code, user.language or "uz", body.purpose)

    return {"success": True, "message": "Tasdiqlash kodi yuborildi."}


@router.post("/verify-otp")
async def verify_otp(
    body: VerifyOTPIn,
    session: AsyncSession = Depends(get_session),
):
    """OTP tekshirish"""
    username = clean_username(body.username)

    result = await session.execute(
        select(OTPCode).where(
            OTPCode.username == username,
            OTPCode.code == body.code,
            OTPCode.used == False,
        ).order_by(OTPCode.created_at.desc())
    )
    otp = result.scalar_one_or_none()

    if not otp or not otp.is_valid():
        raise HTTPException(
            status_code=400,
            detail={"code": "INVALID_OTP", "message": "Noto'g'ri yoki muddati o'tgan kod."}
        )

    return {"success": True, "verified": True}


@router.post("/set-password", response_model=TokenOut)
async def set_password(
    body: SetPasswordIn,
    session: AsyncSession = Depends(get_session),
):
    """OTP tasdiqlash + parol o'rnatish (ro'yxatdan o'tish)"""
    username = clean_username(body.username)

    result = await session.execute(
        select(OTPCode).where(
            OTPCode.username == username,
            OTPCode.code == body.code,
            OTPCode.used == False,
        ).order_by(OTPCode.created_at.desc())
    )
    otp = result.scalar_one_or_none()
    if not otp or not otp.is_valid():
        raise HTTPException(status_code=400, detail={"code": "INVALID_OTP"})

    user_result = await session.execute(
        select(User).where(User.username == username)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if len(body.password) < 6:
        raise HTTPException(
            status_code=400,
            detail={"code": "WEAK_PASSWORD", "message": "Parol kamida 6 ta belgidan iborat bo'lsin."}
        )

    user.password_hash = pwd_ctx.hash(body.password)
    user.web_registered = True
    otp.used = True
    await session.commit()

    token = make_jwt(user.id, user.username or "")
    return TokenOut(
        access_token=token,
        user={
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "language": user.language,
        }
    )


@router.post("/reset-password", response_model=TokenOut)
async def reset_password(
    body: ResetPasswordIn,
    session: AsyncSession = Depends(get_session),
):
    """Parolni tiklash (forgot password)"""
    username = clean_username(body.username)

    result = await session.execute(
        select(OTPCode).where(
            OTPCode.username == username,
            OTPCode.code == body.code,
            OTPCode.used == False,
        ).order_by(OTPCode.created_at.desc())
    )
    otp = result.scalar_one_or_none()
    if not otp or not otp.is_valid():
        raise HTTPException(status_code=400, detail={"code": "INVALID_OTP"})

    user_result = await session.execute(
        select(User).where(User.username == username)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if len(body.new_password) < 6:
        raise HTTPException(
            status_code=400,
            detail={"code": "WEAK_PASSWORD", "message": "Parol kamida 6 ta belgidan iborat bo'lsin."}
        )

    user.password_hash = pwd_ctx.hash(body.new_password)
    otp.used = True
    await session.commit()

    token = make_jwt(user.id, user.username or "")
    return TokenOut(
        access_token=token,
        user={
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "language": user.language,
        }
    )


@router.post("/login", response_model=TokenOut)
async def login(
    body: LoginIn,
    session: AsyncSession = Depends(get_session),
):
    """Username + parol bilan kirish"""
    username = clean_username(body.username)

    result = await session.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()

    if not user or not user.web_registered or not user.password_hash:
        raise HTTPException(
            status_code=401,
            detail={"code": "NOT_REGISTERED", "message": "Foydalanuvchi topilmadi yoki ro'yxatdan o'tmagan."}
        )

    if user.is_banned:
        raise HTTPException(status_code=403, detail={"code": "BANNED", "message": "Akkaunt bloklangan."})

    if not pwd_ctx.verify(body.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail={"code": "WRONG_PASSWORD", "message": "Parol noto'g'ri."}
        )

    token = make_jwt(user.id, user.username or "")
    return TokenOut(
        access_token=token,
        user={
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "language": user.language,
        }
    )


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Joriy foydalanuvchi ma'lumotlari"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "language": current_user.language,
        "web_registered": current_user.web_registered,
    }


@router.get("/user-data")
async def get_user_data(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Dashboard uchun XP, streak, rank ma'lumotlari"""
    from database.models.user import UserXP
    from database.models.games import UserGameStats
    xp_result = await session.execute(
        select(UserXP).where(UserXP.user_id == current_user.id)
    )
    xp_rec = xp_result.scalar_one_or_none()
    xp = xp_rec.total_xp if xp_rec else 0
    streak = xp_rec.current_streak if xp_rec else 0
    quizzes = xp_rec.quizzes_completed if xp_rec else 0
    lessons = xp_rec.lessons_completed if xp_rec else 0

    stats_res = await session.execute(
        select(UserGameStats).where(UserGameStats.user_id == current_user.id)
    )
    stats = stats_res.scalar_one_or_none()
    games_played = stats.total_games_played if stats else 0

    from bot.config import config as cfg
    rank_info = cfg.get_rank(xp)

    return {
        "xp": xp,
        "streak": streak,
        "rank": rank_info["name"],
        "rankEmoji": rank_info["emoji"],
        "quizzesCompleted": quizzes,
        "lessonsCompleted": lessons,
        "gamesPlayed": games_played,
        "level": max(1, xp // 100),
    }
