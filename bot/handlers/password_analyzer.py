"""
CyberMind Uz — Password Analyzer Handler
FSM loop — foydalanuvchi chiqmaguncha parol tekshiradi
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.states.states import PasswordAnalyzer
from bot.services.password_service import PasswordService
from bot.keyboards.keyboards import get_back_keyboard
from bot.middlewares.i18n_middleware import t

router = Router()
password_service = PasswordService()

# Bosh menyu tugmalarini filter
MENU_BUTTONS_UZ = ["🔗 Link tekshirish", "📷 QR tekshirish", "📱 APK tekshirish",
                    "🧠 Scam Detector", "📝 Testlar", "📚 Darslar",
                    "🎮 Cyber Arena", "🏆 Reyting", "🎖️ Yutuqlar",
                    "⚠️ Meni buzishdi!", "⚙️ Sozlamalar", "🏠 Bosh menyu"]
MENU_BUTTONS_RU = ["🔗 Проверить ссылку", "📷 Проверить QR", "📱 Проверить APK",
                    "🧠 Scam Detector", "📝 Тесты", "📚 Уроки",
                    "🎮 Cyber Arena", "🏆 Рейтинг", "🎖️ Достижения",
                    "⚠️ Меня взломали!", "⚙️ Настройки", "🏠 Главное меню"]
MENU_BUTTONS_EN = ["🔗 Check Link", "📷 Scan QR", "📱 Check APK",
                    "🧠 Scam Detector", "📝 Quizzes", "📚 Lessons",
                    "🎮 Cyber Arena", "🏆 Leaderboard", "🎖️ Achievements",
                    "⚠️ I Got Hacked!", "⚙️ Settings", "🏠 Main Menu"]
ALL_MENU_BUTTONS = set(MENU_BUTTONS_UZ + MENU_BUTTONS_RU + MENU_BUTTONS_EN)


@router.message(F.text.in_(["🔐 Parol tekshirish", "🔐 Проверить пароль", "🔐 Check Password"]))
async def enter_password_mode(message: Message, state: FSMContext, lang: str):
    """Parol tekshirish rejimiga kirish"""
    await state.set_state(PasswordAnalyzer.waiting_for_password)
    await message.answer(
        t(lang, "password_mode_start"),
        reply_markup=get_back_keyboard(lang),
        parse_mode="HTML",
    )


@router.message(PasswordAnalyzer.waiting_for_password)
async def analyze_password(message: Message, state: FSMContext,
                            lang: str, db_session):
    """Parolni tahlil qilish — LOOP"""
    text = message.text or ""

    # Menyu tugmasi bosilsa — chiqish
    if text in ALL_MENU_BUTTONS:
        await state.clear()
        return  # main_menu handler ishga tushadi

    if not text:
        await message.answer("✏️ Iltimos, matn ko'rinishida parol yuboring.")
        return

    # Tahlil
    thinking_msg = await message.answer(t(lang, "password_analyzing"))
    result = password_service.analyze(text)

    # Natija
    details_text = "\n".join(result.details[:5]) if result.details else "—"
    recs_text = "\n".join(result.recommendations[:3]) if result.recommendations else "—"

    response = t(
        lang, "password_result",
        bar=result.bar,
        score=result.score,
        crack_time=result.crack_time,
        verdict=result.verdict,
        details=details_text,
        recommendations=recs_text,
    )

    await thinking_msg.delete()
    await message.answer(response, parse_mode="HTML")

    # DB ga saqlash
    try:
        import hashlib
        from database.models.security_models import PasswordCheck
        pw_hash = hashlib.sha256(text.encode()).hexdigest()
        check = PasswordCheck(
            user_id=message.from_user.id,
            password_hash=pw_hash,
            strength_score=result.score,
            entropy=result.entropy,
            crack_time_display=result.crack_time,
            issues="\n".join(result.recommendations[:3]),
        )
        db_session.add(check)
    except Exception:
        pass
