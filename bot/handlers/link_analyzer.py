"""
CyberMind Uz — Link Analyzer Handler
FSM loop — linklar tekshirish
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.states.states import LinkAnalyzer
from bot.services.link_service import LinkService
from bot.keyboards.keyboards import get_back_keyboard
from bot.middlewares.i18n_middleware import t

router = Router()
link_service = LinkService()


@router.message(F.text.in_(["🔗 Link tekshirish", "🔗 Проверить ссылку", "🔗 Check Link"]))
async def enter_link_mode(message: Message, state: FSMContext, lang: str):
    await state.set_state(LinkAnalyzer.waiting_for_link)
    await message.answer(
        t(lang, "link_mode_start"),
        reply_markup=get_back_keyboard(lang),
        parse_mode="HTML",
    )


@router.message(LinkAnalyzer.waiting_for_link)
async def analyze_link(message: Message, state: FSMContext, lang: str, db_session):
    text = message.text or ""

    if not any(c in text for c in [".", "/"]) or len(text) < 4:
        await message.answer("🔗 Iltimos, to'liq link yuboring.\nMisol: https://example.com")
        return

    thinking_msg = await message.answer(t(lang, "link_analyzing"))
    result = link_service.analyze(text)

    issues_text = "\n".join(result.issues[:5]) if result.issues else "✅ Hech qanday muammo topilmadi"
    details_text = "\n".join(result.details[:3]) if result.details else ""
    combined = f"{issues_text}\n{details_text}".strip()

    response = t(
        lang, "link_result",
        domain=result.domain[:50],
        safety_icon=result.safety_icon,
        status=result.status,
        trust=result.trust_score,
        details=combined,
    )

    await thinking_msg.delete()
    await message.answer(response, parse_mode="HTML",
                         disable_web_page_preview=True)

    try:
        from database.models.security_models import LinkCheck
        check = LinkCheck(
            user_id=message.from_user.id,
            url=text[:500],
            domain=result.domain[:100],
            safety_status=result.status,
            trust_score=result.trust_score,
            has_https=result.has_https,
            is_phishing=result.trust_score < 40,
            issues="\n".join(result.issues[:5]),
        )
        db_session.add(check)
    except Exception:
        pass
