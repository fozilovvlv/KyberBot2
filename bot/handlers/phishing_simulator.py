"""
CyberMind Uz — Phishing Simulator Handler
Ta'limiy phishing stsenariylar
"""
import random
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.keyboards import get_phishing_keyboard, get_main_menu
from bot.middlewares.i18n_middleware import t
from database.repositories.user_repo import UserRepository

router = Router()

PHISHING_SCENARIOS = [
    {
        "id": 1,
        "type": "prize",
        "is_scam": True,
        "scenario_uz": """📱 <b>Telegram xabari:</b>

<i>Tabriklaymiz! Siz Samsung Galaxy S24 Ultra yutdingiz! 🎉

Sovg'angizni olish uchun:
1. Quyidagi havolani bosing
2. Ma'lumotlaringizni kiriting
3. 50,000 so'm yetkazib berish to'lovini to'lang

⏰ Taklif 2 soatdan keyin tugaydi!

🔗 https://samsung-prize-uz.tk/claim</i>""",
        "scenario_ru": """📱 <b>Сообщение в Telegram:</b>

<i>Поздравляем! Вы выиграли Samsung Galaxy S24 Ultra! 🎉

Чтобы получить приз:
1. Нажмите на ссылку ниже
2. Введите ваши данные
3. Оплатите 50 000 сум за доставку

⏰ Предложение истекает через 2 часа!

🔗 https://samsung-prize-uz.tk/claim</i>""",
        "scenario_en": """📱 <b>Telegram message:</b>

<i>Congratulations! You've won a Samsung Galaxy S24 Ultra! 🎉

To claim your prize:
1. Click the link below
2. Enter your details
3. Pay 50,000 UZS delivery fee

⏰ Offer expires in 2 hours!

🔗 https://samsung-prize-uz.tk/claim</i>""",
        "signs_uz": "• Hech kimga rasmiy yutqazuv bildirmasligi\n• .tk domeni — xavfli\n• Pul to'lash talab qilinmoqda\n• Shoshilinch muddat (2 soat)\n• Noaniq jo'natuvchi",
        "signs_ru": "• Официальные розыгрыши не требуют оплаты\n• Домен .tk — опасный\n• Требуют оплату\n• Срочный дедлайн (2 часа)\n• Неизвестный отправитель",
        "signs_en": "• Official contests don't require payment\n• .tk domain — suspicious\n• Requesting payment\n• Urgent deadline (2 hours)\n• Unknown sender",
    },
    {
        "id": 2,
        "type": "account_hack",
        "is_scam": True,
        "scenario_uz": """📧 <b>Email xabari:</b>

<i>Mavzu: ⚠️ Sizning Telegram akkauntingiz buzildi!

Hurmatli foydalanuvchi,

Biz sizning akkauntingizga shubhali faoliyat aniqladik. Akkauntingizni himoya qilish uchun darhol quyidagilarni bajaring:

1. Bu havolani bosing: http://t3legram-secure.com/verify
2. Telefon raqamingizni kiriting
3. Kelgan SMS kodni ulashing

Agar 24 soat ichida harakat qilmasangiz, akkauntingiz o'chiriladi.

Telegram Xavfsizlik Guruhi</i>""",
        "scenario_ru": """📧 <b>Email сообщение:</b>

<i>Тема: ⚠️ Ваш аккаунт Telegram был взломан!

Уважаемый пользователь,

Мы обнаружили подозрительную активность. Для защиты аккаунта немедленно:

1. Перейдите по ссылке: http://t3legram-secure.com/verify
2. Введите номер телефона
3. Поделитесь SMS-кодом

Если не предпримете меры в течение 24 часов, аккаунт будет удалён.

Группа безопасности Telegram</i>""",
        "scenario_en": """📧 <b>Email message:</b>

<i>Subject: ⚠️ Your Telegram account has been compromised!

Dear user,

We detected suspicious activity. To protect your account immediately:

1. Click this link: http://t3legram-secure.com/verify
2. Enter your phone number
3. Share the SMS code you receive

If no action is taken within 24 hours, your account will be deleted.

Telegram Security Group</i>""",
        "signs_uz": "• 't3legram' — soxta domen (3 = e)\n• Telegram hech qachon email orqali SMS kod so'ramaydi\n• 'Darhol', '24 soat' — qo'rqitish\n• http (https emas)\n• Noaniq 'Xavfsizlik Guruhi'",
        "signs_ru": "• 't3legram' — поддельный домен (3 вместо e)\n• Telegram никогда не запрашивает SMS-коды по email\n• 'Немедленно', '24 часа' — запугивание\n• http вместо https\n• Неизвестная 'Группа безопасности'",
        "signs_en": "• 't3legram' — fake domain (3 instead of e)\n• Telegram never requests SMS codes via email\n• 'Immediately', '24 hours' — scare tactics\n• http instead of https\n• Vague 'Security Group'",
    },
    {
        "id": 3,
        "type": "scholarship",
        "is_scam": True,
        "scenario_uz": """💬 <b>WhatsApp xabari:</b>

<i>Assalomu alaykum! Men INHA universiteti vakili Jamshid Karimov.

Sizni to'liq grantga tavsiya qilishdi! 🎓

Talablar:
✅ Sizning yoshingiz 18-25
✅ Uzbekiston fuqarosi

Grant miqdori: $5000/yil

Ro'yxatdan o'tish uchun:
1. Pasport nusxasini yuboring
2. Bank karta raqamingizni yuboring
3. 15,000 so'm qayta ishlash to'lovi

📞 Javob uchun vaqt: 3 soat</i>""",
        "scenario_ru": """💬 <b>Сообщение в WhatsApp:</b>

<i>Здравствуйте! Я Джамшид Каримов, представитель университета INHA.

Вас рекомендовали для получения полного гранта! 🎓

Требования:
✅ Возраст 18-25 лет
✅ Гражданин Узбекистана

Размер гранта: $5000/год

Для регистрации:
1. Отправьте копию паспорта
2. Укажите номер банковской карты
3. Оплатите взнос 15 000 сум

📞 Время для ответа: 3 часа</i>""",
        "scenario_en": """💬 <b>WhatsApp message:</b>

<i>Hello! I'm Jamshid Karimov, a representative of INHA University.

You've been recommended for a full scholarship! 🎓

Requirements:
✅ Age 18-25
✅ Citizen of Uzbekistan

Scholarship amount: $5000/year

To register:
1. Send a copy of your passport
2. Provide your bank card number
3. Pay 15,000 UZS processing fee

📞 Response time: 3 hours</i>""",
        "signs_uz": "• Pasport + bank karta so'ralmoqda — HECH QACHON bermang\n• To'lov talab qilinmoqda (haqiqiy grant bepul)\n• 3 soatlik shoshilinch muddat\n• Noma'lum odam orqali aloqa",
        "signs_ru": "• Требуют паспорт + банковскую карту — НИКОГДА не давайте\n• Требуют оплату (настоящий грант бесплатный)\n• Срочный дедлайн — 3 часа\n• Контакт через незнакомого человека",
        "signs_en": "• Requesting passport + bank card — NEVER share these\n• Requiring payment (real grants are free)\n• Urgent 3-hour deadline\n• Contact through an unknown person",
    },
    {
        "id": 4,
        "type": "bank",
        "is_scam": True,
        "scenario_uz": """📱 <b>SMS xabari:</b>

<i>KAPITALBANK: Sizning kartangizda shubhali operatsiya aniqlandi.
Kartani bloklash uchun: 0901234567 ga qo'ng'iroq qiling yoki
http://kapital-bank-uz.xyz/block
Kod: 447821</i>""",
        "scenario_ru": """📱 <b>SMS сообщение:</b>

<i>KAPITALBANK: На вашей карте обнаружена подозрительная операция.
Для блокировки карты позвоните: 0901234567 или
http://kapital-bank-uz.xyz/block
Код: 447821</i>""",
        "scenario_en": """📱 <b>SMS message:</b>

<i>KAPITALBANK: Suspicious activity detected on your card.
To block your card call: 0901234567 or visit
http://kapital-bank-uz.xyz/block
Code: 447821</i>""",
        "signs_uz": "• kapital-bank-uz.xyz — soxta domen\n• Haqiqiy bank SMS da link yubormaydi\n• .xyz — shubhali TLD\n• Raqam rasmiy emas",
        "signs_ru": "• kapital-bank-uz.xyz — поддельный домен\n• Настоящий банк не присылает ссылки в SMS\n• .xyz — подозрительный домен\n• Номер не официальный",
        "signs_en": "• kapital-bank-uz.xyz — fake domain\n• Real banks don't send links via SMS\n• .xyz — suspicious TLD\n• Number is not official",
    },
    {
        "id": 5,
        "type": "job_offer",
        "is_scam": True,
        "scenario_uz": """💼 <b>Telegram xabari:</b>

<i>Salom! Sizni Instagram sahifangiz orqali topdim.

Uy o'tirib ishlash imkoniyati! 💰
Maosh: $500-$3000/oy
Ish vaqti: 2-3 soat/kun
Tajriba shart emas

Boshlash uchun faqat:
• Ro'yxatdan o'tish to'lovi: $20
• Pasport nusxasi

Bugun o'rni band qiling! 10 ta joy qoldi</i>""",
        "signs_uz": "• Ro'yxatdan o'tish to'lovi — FIRIBGARLIK belgisi\n• Pasport so'ralmoqda\n• Juda yuqori maosh, minimal ish\n• '10 ta joy qoldi' — soxta tanqislik",
        "signs_ru": "• Регистрационный взнос — признак МОШЕННИЧЕСТВА\n• Запрашивают паспорт\n• Слишком высокая зарплата, минимум работы\n• '10 мест осталось' — искусственный дефицит",
        "signs_en": "• Registration fee — a FRAUD red flag\n• Requesting passport\n• Unrealistically high salary for minimal work\n• '10 spots left' — artificial scarcity",
    },
]


@router.callback_query(F.data == "start:phishing")
@router.message(F.text.in_(["🎭 Phishing Test", "🎭 Phishing Sim"]))
async def start_phishing(event, state: FSMContext, lang: str):
    """Phishing simulatsiyani boshlash"""
    scenario = random.choice(PHISHING_SCENARIOS)

    if isinstance(event, Message):
        msg_func = event.answer
    else:
        msg_func = event.message.answer

    await msg_func(
        t(lang, "phishing_intro"),
        parse_mode="HTML",
    )

    scenario_text = scenario.get(f"scenario_{lang}", scenario["scenario_uz"])
    await msg_func(
        t(lang, "phishing_scenario", scenario=scenario_text),
        reply_markup=get_phishing_keyboard(scenario["id"], lang),
        parse_mode="HTML",
    )

    if isinstance(event, CallbackQuery):
        await event.answer()


@router.callback_query(F.data.startswith("phish:"))
async def handle_phishing_answer(callback: CallbackQuery, lang: str, db_session):
    parts = callback.data.split(":")
    scenario_id = int(parts[1])
    answer = parts[2]  # "scam" or "legit"

    scenario = next((s for s in PHISHING_SCENARIOS if s["id"] == scenario_id), None)
    if not scenario:
        await callback.answer()
        return

    is_scam = scenario["is_scam"]
    user_answered_scam = answer == "scam"
    is_correct = (is_scam and user_answered_scam) or (not is_scam and not user_answered_scam)
    signs = scenario.get(f"signs_{lang}", scenario.get("signs_uz", ""))
    xp = 15 if is_correct else 5

    # XP berish
    user_repo = UserRepository(db_session)
    await user_repo.add_xp(
        callback.from_user.id, xp,
        "Phishing simulatsiya", "phishing"
    )

    if is_correct:
        response = t(lang, "phishing_correct", xp=xp, signs=signs)
    else:
        response = t(lang, "phishing_wrong", signs=signs)

    await callback.message.edit_reply_markup(reply_markup=None)

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    next_labels = {"uz": "▶️ Keyingi stsenariy", "ru": "▶️ Следующий сценарий", "en": "▶️ Next scenario"}
    home_labels = {"uz": "🏠 Bosh menyu", "ru": "🏠 Главное меню", "en": "🏠 Main Menu"}
    next_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=next_labels.get(lang, "▶️"), callback_data="phishing:next")],
        [InlineKeyboardButton(text=home_labels.get(lang, "🏠"), callback_data="go:home")],
    ])

    await callback.message.answer(response, parse_mode="HTML", reply_markup=next_kb)

    try:
        from database.models.security_models import PhishingLog
        log = PhishingLog(
            user_id=callback.from_user.id,
            scenario_id=scenario_id,
            scenario_type=scenario["type"],
            user_fell_for_it=not is_correct,
            xp_earned=xp,
        )
        db_session.add(log)
    except Exception:
        pass

    await callback.answer("✅" if is_correct else "⚠️")


@router.callback_query(F.data == "phishing:next")
async def next_phishing(callback: CallbackQuery, lang: str):
    scenario = random.choice(PHISHING_SCENARIOS)
    scenario_text = scenario.get(f"scenario_{lang}", scenario["scenario_uz"])
    await callback.message.answer(
        t(lang, "phishing_scenario", scenario=scenario_text),
        reply_markup=get_phishing_keyboard(scenario["id"], lang),
        parse_mode="HTML",
    )
    await callback.answer()
