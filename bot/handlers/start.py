"""
CyberMind Uz — Start Handler
/start komandasi va til tanlash
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import CommandStart

from bot.states.states import LanguageSetup
from bot.keyboards.keyboards import get_main_menu, get_language_keyboard
from bot.middlewares.i18n_middleware import t
from database.repositories.user_repo import UserRepository
from bot.config import config

router = Router()

# Barcha tillardagi "Bosh menyu" tugmalari
HOME_BUTTONS = ["🏠 Bosh menyu", "🏠 Главное меню", "🏠 Home"]


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext,
                    db_session, lang: str, db_user=None, is_new_user: bool = False):
    """Bot ishga tushganda"""
    await state.clear()
    user_repo = UserRepository(db_session)

    if is_new_user or db_user is None:
        # Yangi foydalanuvchi — til tanlash
        await message.answer(
            t("uz", "welcome_new", name=message.from_user.first_name),
            reply_markup=get_language_keyboard(),
            parse_mode="HTML",
        )
        await state.set_state(LanguageSetup.choosing_language)
    else:
        # Qaytgan foydalanuvchi — streak yangilash
        xp_record = await user_repo.get_xp(message.from_user.id)
        xp = xp_record.total_xp if xp_record else 0
        streak = xp_record.current_streak if xp_record else 0
        rank_info = config.get_rank(xp)

        await message.answer(
            t(lang, "welcome_back",
              name=db_user.first_name,
              streak=streak,
              xp=xp,
              rank=rank_info["name"]),
            reply_markup=get_main_menu(lang),
            parse_mode="HTML",
        )


@router.message(F.text.in_(HOME_BUTTONS))
async def go_home_message(message: Message, state: FSMContext,
                           db_session, lang: str, db_user=None):
    """Reply keyboard — Bosh menyu tugmasi (barcha tillar)"""
    await state.clear()
    user_repo = UserRepository(db_session)
    xp_record = await user_repo.get_xp(message.from_user.id)
    xp = xp_record.total_xp if xp_record else 0
    streak = xp_record.current_streak if xp_record else 0
    rank_info = config.get_rank(xp)

    name = db_user.first_name if db_user else message.from_user.first_name
    await message.answer(
        t(lang, "welcome_back", name=name, streak=streak, xp=xp, rank=rank_info["name"]),
        reply_markup=get_main_menu(lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("lang:"))
async def choose_language(callback: CallbackQuery, state: FSMContext,
                           db_session, lang: str):
    """Til tanlash callback"""
    chosen_lang = callback.data.split(":")[1]
    user_repo = UserRepository(db_session)

    await user_repo.update_language(callback.from_user.id, chosen_lang)

    lang_names = {"uz": "O'zbekcha 🇺🇿", "ru": "Русский 🇷🇺", "en": "English 🇬🇧"}
    lang_name = lang_names.get(chosen_lang, "O'zbekcha")

    await callback.message.edit_text(
        f"✅ Til tanlandi: {lang_name}\n\nSalomlamoqdamiz! 🎉",
        parse_mode="HTML",
    )

    # Asosiy menyu
    xp_record = await user_repo.get_xp(callback.from_user.id)
    xp = xp_record.total_xp if xp_record else 0
    from bot.config import config
    rank_info = config.get_rank(xp)

    await callback.message.answer(
        t(chosen_lang, "welcome_back",
          name=callback.from_user.first_name,
          streak=0, xp=0,
          rank=rank_info["name"]),
        reply_markup=get_main_menu(chosen_lang),
        parse_mode="HTML",
    )

    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "go:home")
async def go_home(callback: CallbackQuery, state: FSMContext,
                  db_session, lang: str):
    """Bosh menyuga qaytish"""
    await state.clear()
    user_repo = UserRepository(db_session)
    xp_record = await user_repo.get_xp(callback.from_user.id)
    xp = xp_record.total_xp if xp_record else 0
    from bot.config import config
    rank_info = config.get_rank(xp)

    await callback.message.answer(
        t(lang, "main_menu"),
        reply_markup=get_main_menu(lang),
        parse_mode="HTML",
    )
    await callback.answer()
