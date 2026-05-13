"""
CyberMind Uz — Gamification Service
XP, Level, Achievement, Streak tizimi
"""
from __future__ import annotations
from typing import Optional, List, Dict
from database.repositories.user_repo import UserRepository
from database.repositories.quiz_repo import QuizRepository
from bot.config import config


class GamificationService:
    """Gamification mantiqi"""

    def __init__(self, user_repo: UserRepository, quiz_repo: QuizRepository):
        self.user_repo = user_repo
        self.quiz_repo = quiz_repo

    async def award_quiz_xp(self, user_id: int, score: int,
                             total: int, difficulty: str) -> dict:
        """Quiz uchun XP berish"""
        base_xp = config.xp_per_quiz
        correct = int(score / 100 * total)

        # Difficulty multiplier
        multipliers = {"easy": 1.0, "medium": 1.5, "hard": 2.0, "adaptive": 1.5}
        multiplier = multipliers.get(difficulty, 1.0)

        # XP hisoblash
        xp = int(base_xp * (score / 100) * multiplier)

        # Perfect score bonus
        if score == 100:
            xp += config.xp_perfect_score_bonus

        if xp == 0:
            xp = 1  # Kamida 1 XP

        new_total = await self.user_repo.add_xp(
            user_id, xp, f"Quiz: {score}% ({difficulty})", "quiz"
        )

        # XP record yangilash
        xp_record = await self.user_repo.get_xp(user_id)
        if xp_record:
            xp_record.quizzes_completed += 1
            if score == 100:
                xp_record.perfect_scores += 1

        return {
            "xp_earned": xp,
            "new_total": new_total,
            "level_up": self._check_level_up(new_total - xp, new_total),
        }

    async def award_lesson_xp(self, user_id: int, lesson_xp: int) -> dict:
        """Dars uchun XP berish"""
        new_total = await self.user_repo.add_xp(
            user_id, lesson_xp, "Dars tugallandi", "lesson"
        )
        xp_record = await self.user_repo.get_xp(user_id)
        if xp_record:
            xp_record.lessons_completed += 1

        return {
            "xp_earned": lesson_xp,
            "new_total": new_total,
            "level_up": self._check_level_up(new_total - lesson_xp, new_total),
        }

    async def check_achievements(self, user_id: int) -> List[Dict]:
        """Yangi achievementlarni tekshirish"""
        xp_record = await self.user_repo.get_xp(user_id)
        if not xp_record:
            return []

        earned = []

        # Yutuq shartlari
        checks = [
            ("first_quiz", xp_record.quizzes_completed >= 1,
             "🎯", "Birinchi Test", "Birinchi testni tugatdingiz!", 50),
            ("quiz_master_10", xp_record.quizzes_completed >= 10,
             "📝", "Test Ustasi", "10 ta test bajardingiz!", 100),
            ("quiz_master_50", xp_record.quizzes_completed >= 50,
             "🏆", "Quiz Champion", "50 ta test bajardingiz!", 200),
            ("perfect_score", xp_record.perfect_scores >= 1,
             "⭐", "Mukammal Natija", "100% ball oldingiz!", 75),
            ("streak_7", xp_record.current_streak >= 7,
             "🔥", "Haftalik Streak", "7 kun ketma-ket kirish!", 100),
            ("streak_30", xp_record.current_streak >= 30,
             "💎", "Oylik Streak", "30 kun ketma-ket kirish!", 300),
            ("first_lesson", xp_record.lessons_completed >= 1,
             "📚", "Talaba", "Birinchi darsni tugatdingiz!", 50),
            ("xp_1000", xp_record.total_xp >= 1000,
             "⚡", "1000 XP Club", "1000 XP to'pladingiz!", 150),
            ("xp_5000", xp_record.total_xp >= 5000,
             "🌟", "Elite", "5000 XP to'pladingiz!", 500),
        ]

        for code, condition, emoji, name, desc, xp_reward in checks:
            if condition:
                already_earned = await self._has_achievement(user_id, code)
                if not already_earned:
                    await self._grant_achievement(
                        user_id, code, emoji, name, desc, xp_reward
                    )
                    earned.append({
                        "code": code,
                        "emoji": emoji,
                        "name": name,
                        "description": desc,
                        "xp": xp_reward,
                    })

        return earned

    async def update_streak(self, user_id: int) -> int:
        """Streak yangilash"""
        await self.user_repo.update_streak(user_id)
        xp_record = await self.user_repo.get_xp(user_id)
        if xp_record and xp_record.current_streak > 1:
            streak_xp = config.xp_per_streak * min(xp_record.current_streak, 30)
            await self.user_repo.add_xp(
                user_id, streak_xp,
                f"{xp_record.current_streak} kunlik streak!", "streak"
            )
        return xp_record.current_streak if xp_record else 1

    def _check_level_up(self, old_xp: int, new_xp: int) -> Optional[dict]:
        old_rank = config.get_rank(old_xp)
        new_rank = config.get_rank(new_xp)
        if old_rank["name"] != new_rank["name"]:
            return {"old": old_rank["name"], "new": new_rank["name"]}
        return None

    async def _has_achievement(self, user_id: int, code: str) -> bool:
        """Achievement allaqachon berilganmi?"""
        from sqlalchemy import select
        from database.models.gamification import UserAchievement, Achievement
        # Soddalashtirilgan tekshirish — to'liq implementatsiya DB session kerak
        return False

    async def _grant_achievement(self, user_id: int, code: str, emoji: str,
                                  name: str, desc: str, xp: int):
        """Achievement berish"""
        await self.user_repo.add_xp(
            user_id, xp, f"Achievement: {name}", "achievement"
        )
