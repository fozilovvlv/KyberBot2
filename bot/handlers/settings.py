"""
CyberMind Uz — Settings Handler
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.keyboards import get_settings_keyboard, get_language_keyboard, get_main_menu
from bot.middlewares.i18n_middleware import t
from database.repositories.user_repo import UserRepository

router = Router()


@router.message(F.text.in_(["⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"]))
async def show_settings(message: Message, lang: str, db_session):
    user_repo = UserRepository(db_session)
    result = await db_session.execute(
        __import__("sqlalchemy", fromlist=["select"]).select(
            __import__("database.models.user", fromlist=["UserSettings"]).UserSettings
        ).where(
            __import__("database.models.user", fromlist=["UserSettings"]).UserSettings.user_id == message.from_user.id
        )
    )
    settings = result.scalar_one_or_none()
    notifications = settings.notifications_enabled if settings else True

    lang_names = {"uz": "O'zbekcha 🇺🇿", "ru": "Русский 🇷🇺", "en": "English 🇬🇧"}

    await message.answer(
        t(lang, "settings_menu",
          language=lang_names.get(lang, "O'zbekcha"),
          notifications="✅" if notifications else "❌"),
        reply_markup=get_settings_keyboard(lang, notifications),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "settings:language")
async def settings_language(callback: CallbackQuery, state: FSMContext, lang: str):
    await callback.message.edit_text(
        t(lang, "settings_choose_lang"),
        reply_markup=get_language_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:notifications")
async def toggle_notifications(callback: CallbackQuery, lang: str, db_session):
    from sqlalchemy import select
    from database.models.user import UserSettings

    result = await db_session.execute(
        select(UserSettings).where(UserSettings.user_id == callback.from_user.id)
    )
    settings = result.scalar_one_or_none()
    if settings:
        settings.notifications_enabled = not settings.notifications_enabled
        notif = settings.notifications_enabled
    else:
        notif = True

    lang_names = {"uz": "O'zbekcha 🇺🇿", "ru": "Русский 🇷🇺", "en": "English 🇬🇧"}
    await callback.message.edit_text(
        t(lang, "settings_menu",
          language=lang_names.get(lang, "O'zbekcha"),
          notifications="✅" if notif else "❌"),
        reply_markup=get_settings_keyboard(lang, notif),
        parse_mode="HTML",
    )
    await callback.answer(t(lang, "settings_saved"))
