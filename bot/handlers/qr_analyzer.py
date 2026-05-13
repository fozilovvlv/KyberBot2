"""
CyberMind Uz — QR Analyzer Handler
Rasm ichidan QR kod o'qib, tahlil qilish
"""
import io
from aiogram import Router, F
from aiogram.types import Message, PhotoSize
from aiogram.fsm.context import FSMContext

from bot.states.states import QRAnalyzer
from bot.services.link_service import LinkService
from bot.keyboards.keyboards import get_back_keyboard
from bot.middlewares.i18n_middleware import t

router = Router()
link_service = LinkService()


from typing import Optional


def decode_qr(image_bytes: bytes) -> Optional[str]:
    """QR kodni rasmdan o'qish"""
    try:
        from PIL import Image
        from pyzbar.pyzbar import decode
        img = Image.open(io.BytesIO(image_bytes))
        decoded = decode(img)
        if decoded:
            return decoded[0].data.decode("utf-8")
        return None
    except ImportError:
        # pyzbar o'rnatilmagan — simulatsiya
        return None
    except Exception:
        return None


@router.message(F.text.in_(["📷 QR tekshirish", "📷 Проверить QR", "📷 Scan QR"]))
async def enter_qr_mode(message: Message, state: FSMContext, lang: str):
    await state.set_state(QRAnalyzer.waiting_for_qr)
    await message.answer(
        t(lang, "qr_mode_start"),
        reply_markup=get_back_keyboard(lang),
        parse_mode="HTML",
    )


@router.message(QRAnalyzer.waiting_for_qr, F.photo)
async def analyze_qr_photo(message: Message, state: FSMContext,
                             lang: str, db_session):
    """QR kod rasmini tahlil qilish"""
    thinking_msg = await message.answer(t(lang, "qr_analyzing"))

    try:
        # Eng katta rasmni olish
        photo: PhotoSize = message.photo[-1]
        bot = message.bot
        file = await bot.get_file(photo.file_id)
        file_data = await bot.download_file(file.file_path)
        image_bytes = file_data.read()

        # QR o'qish
        decoded_url = decode_qr(image_bytes)

        if not decoded_url:
            await thinking_msg.delete()
            await message.answer(t(lang, "qr_no_code"))
            return

        # URL tahlil
        result = link_service.analyze(decoded_url)

        # QR turi aniqlash
        if decoded_url.startswith("http"):
            qr_type = "URL"
        elif decoded_url.startswith("tel:"):
            qr_type = "📞 Telefon raqami"
        elif decoded_url.startswith("mailto:"):
            qr_type = "📧 Email"
        elif decoded_url.startswith("WIFI:"):
            qr_type = "📶 WiFi"
        else:
            qr_type = "📄 Matn"

        issues = "\n".join(result.issues[:5]) if result.issues else "✅ Muammo topilmadi"

        response = t(
            lang, "qr_result",
            url=decoded_url[:100],
            safety_icon=result.safety_icon,
            status=result.status,
            trust=result.trust_score,
            details=f"🏷️ Tur: {qr_type}\n{issues}",
        )

        await thinking_msg.delete()
        await message.answer(response, parse_mode="HTML",
                             disable_web_page_preview=True)

        try:
            from database.models.security_models import QRCheck
            check = QRCheck(
                user_id=message.from_user.id,
                decoded_url=decoded_url[:500],
                qr_type=qr_type[:30],
                safety_status=result.status,
                trust_score=result.trust_score,
                issues="\n".join(result.issues[:5]),
            )
            db_session.add(check)
        except Exception:
            pass

    except Exception as e:
        await thinking_msg.delete()
        await message.answer(f"❌ QR o'qishda xatolik: {str(e)[:100]}")


@router.message(QRAnalyzer.waiting_for_qr)
async def qr_wrong_type(message: Message, lang: str):
    if message.text and message.text not in [
        "🏠 Bosh menyu", "🏠 Главное меню", "🏠 Main Menu"
    ]:
        await message.answer("📷 Iltimos, QR kod rasmini yuboring (foto sifatida).")
