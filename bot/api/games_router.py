"""
CyberMind Uz — Mini Games API Router
5 ta mini o'yin uchun backend
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.base import AsyncSessionLocal
from database.models.user import User, UserXP
from database.models.games import GameScore, UserGameStats
from bot.api.auth_router import get_current_user

router = APIRouter(prefix="/api/games", tags=["games"])

GAMES = [
    {
        "id": "password",
        "name_uz": "Parol Kuchi",
        "name_ru": "Сила Пароля",
        "name_en": "Password Strength",
        "icon": "🔐",
        "desc_uz": "Parol kuchini baholang va eng kuchli parolni yarating",
        "desc_ru": "Оцените силу пароля и создайте самый сильный",
        "desc_en": "Rate password strength and create the strongest one",
        "max_xp": 50,
        "color": "#0066cc",
    },
    {
        "id": "phishing",
        "name_uz": "Fishing Detector",
        "name_ru": "Детектор Фишинга",
        "name_en": "Phishing Detector",
        "icon": "🎣",
        "desc_uz": "Phishing emaillarni aniqlang — vaqt belgilangan!",
        "desc_ru": "Определите фишинговые письма — время ограничено!",
        "desc_en": "Identify phishing emails — time limited!",
        "max_xp": 60,
        "color": "#cc4400",
    },
    {
        "id": "quiz_blitz",
        "name_uz": "Quiz Blitz",
        "name_ru": "Квиз Блиц",
        "name_en": "Quiz Blitz",
        "icon": "⚡",
        "desc_uz": "30 soniyada imkon qadar ko'proq savol javoblang",
        "desc_ru": "Ответьте на как можно больше вопросов за 30 секунд",
        "desc_en": "Answer as many questions as possible in 30 seconds",
        "max_xp": 70,
        "color": "#cc9900",
    },
    {
        "id": "cipher",
        "name_uz": "Cipher Decoder",
        "name_ru": "Дешифратор",
        "name_en": "Cipher Decoder",
        "icon": "🔢",
        "desc_uz": "Shifrlangan xabarlarni hal qiling",
        "desc_ru": "Расшифруйте закодированные сообщения",
        "desc_en": "Decode encrypted messages",
        "max_xp": 80,
        "color": "#006633",
    },
    {
        "id": "defense",
        "name_uz": "Network Defense",
        "name_ru": "Защита Сети",
        "name_en": "Network Defense",
        "icon": "🛡️",
        "desc_uz": "Tarmoq hujumlarini bloklang — mudofaaingizni kuchaytiring!",
        "desc_ru": "Блокируйте сетевые атаки — укрепите оборону!",
        "desc_en": "Block network attacks — strengthen your defense!",
        "max_xp": 100,
        "color": "#660099",
    },
]


class SubmitScoreIn(BaseModel):
    game_id: str
    score: int
    duration_seconds: Optional[int] = 0
    level_reached: Optional[int] = 1


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


@router.get("/list")
async def get_games_list(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Barcha o'yinlar ro'yxati + foydalanuvchi rekordi"""
    stats_res = await session.execute(
        select(UserGameStats).where(UserGameStats.user_id == current_user.id)
    )
    stats = stats_res.scalar_one_or_none()

    result = []
    for g in GAMES:
        best = 0
        if stats:
            best = getattr(stats, f"{g['id']}_best", 0) or 0
        result.append({**g, "user_best": best})

    return {"games": result}


@router.post("/submit-score")
async def submit_score(
    body: SubmitScoreIn,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """O'yin natijasini saqlash va XP berish"""
    valid_ids = {g["id"] for g in GAMES}
    if body.game_id not in valid_ids:
        raise HTTPException(status_code=400, detail="Noto'g'ri o'yin ID")

    # O'yin ma'lumotlari
    game_info = next(g for g in GAMES if g["id"] == body.game_id)
    max_xp = game_info["max_xp"]

    # XP hisoblash (score proportsional)
    xp_earned = min(int((body.score / 100) * max_xp), max_xp)

    # Score saqlash
    score_entry = GameScore(
        user_id=current_user.id,
        game_id=body.game_id,
        score=body.score,
        xp_earned=xp_earned,
        duration_seconds=body.duration_seconds,
        level_reached=body.level_reached,
        played_at=datetime.utcnow(),
    )
    session.add(score_entry)

    # UserGameStats yangilash
    stats_res = await session.execute(
        select(UserGameStats).where(UserGameStats.user_id == current_user.id)
    )
    stats = stats_res.scalar_one_or_none()
    if not stats:
        stats = UserGameStats(user_id=current_user.id)
        session.add(stats)

    stats.total_games_played = (stats.total_games_played or 0) + 1
    stats.total_xp_from_games = (stats.total_xp_from_games or 0) + xp_earned

    current_best = getattr(stats, f"{body.game_id}_best", 0) or 0
    if body.score > current_best:
        setattr(stats, f"{body.game_id}_best", body.score)

    # UserXP yangilash
    xp_res = await session.execute(
        select(UserXP).where(UserXP.user_id == current_user.id)
    )
    xp_rec = xp_res.scalar_one_or_none()
    if xp_rec:
        xp_rec.total_xp = (xp_rec.total_xp or 0) + xp_earned

    await session.commit()

    return {
        "success": True,
        "score": body.score,
        "xp_earned": xp_earned,
        "new_best": body.score > current_best,
    }


@router.get("/leaderboard/{game_id}")
async def get_game_leaderboard(
    game_id: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """O'yin reytingi — top 10"""
    valid_ids = {g["id"] for g in GAMES}
    if game_id not in valid_ids:
        raise HTTPException(status_code=400, detail="Noto'g'ri o'yin ID")

    # Top 10 o'yinchilar
    field = f"{game_id}_best"
    stats_res = await session.execute(
        select(UserGameStats, User)
        .join(User, User.id == UserGameStats.user_id)
        .order_by(getattr(UserGameStats, field).desc())
        .limit(10)
    )
    rows = stats_res.all()

    leaderboard = []
    for i, (stats, user) in enumerate(rows):
        best = getattr(stats, field, 0) or 0
        leaderboard.append({
            "rank": i + 1,
            "username": user.username or user.first_name,
            "first_name": user.first_name,
            "best_score": best,
            "is_current_user": user.id == current_user.id,
        })

    return {"game_id": game_id, "leaderboard": leaderboard}


@router.get("/my-stats")
async def get_my_stats(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Foydalanuvchi o'yin statistikasi"""
    stats_res = await session.execute(
        select(UserGameStats).where(UserGameStats.user_id == current_user.id)
    )
    stats = stats_res.scalar_one_or_none()

    result = {
        "total_games_played": 0,
        "total_xp_from_games": 0,
        "bests": {}
    }
    if stats:
        result["total_games_played"] = stats.total_games_played or 0
        result["total_xp_from_games"] = stats.total_xp_from_games or 0
        for g in GAMES:
            result["bests"][g["id"]] = getattr(stats, f"{g['id']}_best", 0) or 0

    return result
