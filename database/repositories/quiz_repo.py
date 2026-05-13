"""
CyberMind Uz — Quiz Repository
"""
from __future__ import annotations
import random
from typing import Optional, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.education import Question, Quiz, QuizResult, Lesson, LessonProgress


class QuizRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_random_questions(self, topic: str, difficulty: str,
                                   count: int = 5) -> List[Question]:
        """Random savollar tanlash"""
        query = select(Question).where(
            Question.is_active == True,
            Question.topic == topic,
        )
        if difficulty != "adaptive":
            query = query.where(Question.difficulty == difficulty)

        result = await self.session.execute(query)
        all_q = result.scalars().all()

        if len(all_q) <= count:
            return list(all_q)
        return random.sample(list(all_q), count)

    async def get_topics(self) -> List[str]:
        result = await self.session.execute(
            select(Question.topic).distinct().where(Question.is_active == True)
        )
        return [r[0] for r in result.all()]

    async def save_result(self, user_id: int, topic: str, score: int,
                          total: int, correct: int, xp: int,
                          difficulty: str, time_spent: int = 0) -> QuizResult:
        result = QuizResult(
            user_id=user_id,
            topic=topic,
            score=score,
            total_questions=total,
            correct_answers=correct,
            xp_earned=xp,
            difficulty=difficulty,
            time_spent_seconds=time_spent,
        )
        self.session.add(result)
        await self.session.flush()
        return result

    async def get_user_stats(self, user_id: int) -> dict:
        result = await self.session.execute(
            select(
                func.count(QuizResult.id),
                func.avg(QuizResult.score),
                func.sum(QuizResult.xp_earned),
            ).where(QuizResult.user_id == user_id)
        )
        row = result.one()
        return {
            "total_quizzes": row[0] or 0,
            "avg_score": round(row[1] or 0, 1),
            "total_xp": row[2] or 0,
        }

    async def get_all_lessons(self) -> List[Lesson]:
        result = await self.session.execute(
            select(Lesson).where(Lesson.is_active == True).order_by(Lesson.order_index)
        )
        return result.scalars().all()

    async def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        result = await self.session.execute(
            select(Lesson).where(Lesson.id == lesson_id)
        )
        return result.scalar_one_or_none()

    async def mark_lesson_complete(self, user_id: int, lesson_id: int) -> bool:
        """Darsni tugallangan deb belgilash"""
        from datetime import datetime
        result = await self.session.execute(
            select(LessonProgress).where(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id,
            )
        )
        progress = result.scalar_one_or_none()
        if progress and progress.completed:
            return False  # Allaqachon tugallangan

        if not progress:
            progress = LessonProgress(user_id=user_id, lesson_id=lesson_id)
            self.session.add(progress)

        progress.completed = True
        progress.completed_at = datetime.utcnow()
        await self.session.flush()
        return True

    async def get_question_count(self, topic: str) -> int:
        result = await self.session.execute(
            select(func.count(Question.id)).where(
                Question.is_active == True,
                Question.topic == topic,
            )
        )
        return result.scalar() or 0
