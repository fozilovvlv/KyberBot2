"""
CyberMind Uz — Auth Middleware
Foydalanuvchini ro'yxatdan o'tkazish va tekshirish
"""
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from loguru import logger


class AuthMiddleware(BaseMiddleware):
    """Har bir foydalanuvchini avtomatik ro'yxatdan o'tkazadi"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = None
        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user

        if user and "db_session" in data:
            try:
                from database.repositories.user_repo import UserRepository
                repo = UserRepository(data["db_session"])
                db_user, is_new = await repo.get_or_create(
                    user_id=user.id,
                    first_name=user.first_name or "User",
                    username=user.username,
                    last_name=user.last_name,
                )

                # Ban tekshirish
                if db_user.is_banned:
                    if isinstance(event, Message):
                        await event.answer("🚫 Siz bloklangansiz.")
                    return

                data["db_user"] = db_user
                data["is_new_user"] = is_new

            except Exception as e:
                logger.error(f"AuthMiddleware error: {e}")
                data["db_user"] = None
                data["is_new_user"] = False

        return await handler(event, data)
