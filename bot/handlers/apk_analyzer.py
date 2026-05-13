"""
CyberMind Uz — APK Analyzer Handler
FSM loop — APK fayllarini tekshirish
"""
from aiogram import Router, F
from aiogram.types import Message, Document
from aiogram.fsm.context import FSMContext

from bot.states.states import APKAnalyzer
from bot.services.apk_service import APKService
from bot.keyboards.keyboards import get_back_keyboard
from bot.middlewares.i18n_middleware import t

router = Router()
apk_service = APKService()

MAX_APK_SIZE = 50 * 1024 * 1024  # 50 MB


@router.message(F.text.in_(["📱 APK tekshirish", "📱 Проверить APK", "📱 Check APK"]))
async def enter_apk_mode(message: Message, state: FSMContext, lang: str):
    await state.set_state(APKAnalyzer.waiting_for_apk)
    await message.answer(
        t(lang, "apk_mode_start"),
        reply_markup=get_back_keyboard(lang),
        parse_mode="HTML",
    )


@router.message(APKAnalyzer.waiting_for_apk, F.document)
async def analyze_apk(message: Message, state: FSMContext,
                       lang: str, db_session):
    doc: Document = message.document

    # APK tekshirish
    if not doc.file_name or not doc.file_name.lower().endswith(".apk"):
        await message.answer("❌ Faqat .apk fayl yuboring!")
        return

    # Hajm tekshirish
    if doc.file_size > MAX_APK_SIZE:
        await message.answer(t(lang, "apk_too_large"))
        return

    thinking_msg = await message.answer(t(lang, "apk_analyzing"))

    try:
        # Faylni yuklab olish
        bot = message.bot
        file = await bot.get_file(doc.file_id)
        file_data = await bot.download_file(file.file_path)
        file_bytes = file_data.read()

        result = apk_service.analyze(file_bytes, doc.file_name)

        # Xavfli ruxsatlar matni
        if result.dangerous_permissions:
            perm_text = "\n".join(
                f"  • {desc} ({risk}% xavf)"
                for _, desc, risk in result.dangerous_permissions[:5]
            )
        else:
            perm_text = "  ✅ Xavfli ruxsatlar topilmadi"

        verdict_full = f"{result.verdict_emoji} {result.verdict}"

        response = t(
            lang, "apk_result",
            package=result.package_name[:50],
            bar=result.bar,
            dangerous=len(result.dangerous_permissions),
            total=result.total_permissions,
            verdict=verdict_full,
            malware=result.malware_probability,
            spyware=result.spyware_probability,
        )

        await thinking_msg.delete()
        await message.answer(
            response + f"\n\n⚠️ <b>Xavfli ruxsatlar:</b>\n{perm_text}",
            parse_mode="HTML",
        )

        try:
            from database.models.security_models import APKCheck
            check = APKCheck(
                user_id=message.from_user.id,
                file_name=doc.file_name[:100],
                file_size_bytes=doc.file_size or 0,
                package_name=result.package_name[:100],
                malware_probability=result.malware_probability,
                spyware_probability=result.spyware_probability,
                dangerous_permissions=len(result.dangerous_permissions),
                security_score=result.security_score,
                verdict=result.status if hasattr(result, 'status') else "analyzed",
            )
            db_session.add(check)
        except Exception:
            pass

    except Exception as e:
        await thinking_msg.delete()
        await message.answer(f"❌ APK tahlil qilishda xatolik: {str(e)[:100]}")


@router.message(APKAnalyzer.waiting_for_apk)
async def apk_wrong_type(message: Message, lang: str):
    await message.answer("📱 Iltimos, .apk fayl yuboring (hujjat sifatida).")
