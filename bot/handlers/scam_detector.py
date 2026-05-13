"""
CyberMind Uz — Scam Detector Handler
FSM loop — matn tahlili
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.states.states import ScamDetector
from bot.services.scam_service import ScamService
from bot.keyboards.keyboards import get_back_keyboard
from bot.middlewares.i18n_middleware import t

router = Router()
scam_service = ScamService()


@router.message(F.text.in_(["🧠 Scam Detector"]))
async def enter_scam_mode(message: Message, state: FSMContext, lang: str):
    await state.set_state(ScamDetector.waiting_for_text)
    await message.answer(
        t(lang, "scam_mode_start"),
        reply_markup=get_back_keyboard(lang),
        parse_mode="HTML",
    )


@router.message(ScamDetector.waiting_for_text)
async def analyze_scam(message: Message, state: FSMContext,
                        lang: str, db_session):
    text = message.text or ""

    # Menyu tugmasi
    if text in ["🏠 Bosh menyu", "🏠 Главное меню", "🏠 Main Menu"]:
        await state.clear()
        return

    if len(text) < 10:
        await message.answer("✏️ Iltimos, kamida 10 ta belgili matn yuboring.")
        return

    thinking_msg = await message.answer(t(lang, "scam_analyzing"))
    result = scam_service.analyze(text, lang)

    tactics_text = "\n".join(result.tactics_found) if result.tactics_found else "—"
    advice_text = "\n".join(result.advice[:2]) if result.advice else "—"

    response = t(
        lang, "scam_result",
        verdict_icon=result.verdict_icon,
        verdict=result.verdict,
        probability=result.probability,
        tactics=f"🎭 <b>Topilgan taktikalar:</b>\n{tactics_text}",
        advice=advice_text,
    )

    await thinking_msg.delete()
    await message.answer(response, parse_mode="HTML")

    try:
        from database.models.security_models import ScamDetection
        detection = ScamDetection(
            user_id=message.from_user.id,
            text_snippet=text[:200],
            scam_probability=result.probability,
            verdict=result.verdict[:16],
            tactics_found=tactics_text[:500],
        )
        db_session.add(detection)
    except Exception:
        pass
