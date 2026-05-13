"""
CyberMind Uz — Rate Limit Middleware
Anti-spam himoya
"""
import time
from typing import Any, Awaitable, Callable, Dict, List
from collections import defaultdict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message
from bot.config import config


class RateLimitMiddleware(BaseMiddleware):
    """Foydalanuvchi xabarlarini tezligini cheklash"""

    def __init__(self):
        self.user_messages: Dict[int, List[float]] = defaultdict(list)
        self.max_messages = config.rate_limit_messages
        self.window = config.rate_limit_window

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id if event.from_user else None
        if not user_id:
            return await handler(event, data)

        now = time.time()
        # Eski xabarlarni tozalash
        self.user_messages[user_id] = [
            t for t in self.user_messages[user_id]
            if now - t < self.window
        ]

        if len(self.user_messages[user_id]) >= self.max_messages:
            lang = data.get("lang", "uz")
            from bot.middlewares.i18n_middleware import t as translate
            await event.answer(
                translate(lang, "rate_limit", seconds=self.window)
            )
            return  # Handler ni chaqirmaymiz

        self.user_messages[user_id].append(now)
        return await handler(event, data)
