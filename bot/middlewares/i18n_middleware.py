"""
CyberMind Uz — i18n Middleware
Foydalanuvchi tiliga qarab avtomatik tarjima
"""
import json
import os
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery


def load_locale(lang: str) -> dict:
    """Tarjima faylini yuklash"""
    locale_dir = os.path.join(os.path.dirname(__file__), "..", "locales")
    filepath = os.path.join(locale_dir, f"{lang}.json")

    if not os.path.exists(filepath):
        # Fallback to English if the requested language file is missing
        filepath = os.path.join(locale_dir, "en.json")

    with open(filepath, encoding="utf-8") as f:
        return json.load(f)


# Cache tarjimalar
_locale_cache: Dict[str, Dict] = {}


def get_locale(lang: str) -> dict:
    if lang not in _locale_cache:
        _locale_cache[lang] = load_locale(lang)
    return _locale_cache[lang]


def t(lang: str, key: str, **kwargs) -> str:
    """Translate — asosiy tarjima funksiyasi"""
    locale = get_locale(lang)
    text = locale.get(key, key)  # Key topilmasa, keyni qaytaradi
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, ValueError):
            pass
    return text


class I18nMiddleware(BaseMiddleware):
    """Har bir so'rovga til ma'lumotini qo'shadi"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # User ID olish
        user_id = None
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
        elif isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id

        # DB dan tilni olish
        lang = "uz"  # Default
        if user_id and "db_session" in data:
            try:
                from database.repositories.user_repo import UserRepository
                repo = UserRepository(data["db_session"])
                lang = await repo.get_language(user_id)
            except Exception:
                pass

        # Data ga qo'shish
        data["lang"] = lang
        data["t"] = lambda key, **kw: t(lang, key, **kw)

        return await handler(event, data)
