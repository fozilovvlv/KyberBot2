"""
CyberMind Uz — Cyber Emergency Handler
Favqulodda vaziyat — 3 tilda qadamli ko'rsatmalar
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from bot.keyboards.keyboards import get_emergency_keyboard, get_main_menu
from bot.middlewares.i18n_middleware import t

router = Router()

# ── 3 tilda to'liq qo'llanmalar ─────────────────────────────────────────────

EMERGENCY_GUIDES = {
    "telegram": {
        "uz": """🔐 <b>TELEGRAM HIMOYA — Tezkor qadamlar</b>

1️⃣ <b>Sessiyalarni tekshiring</b>
   Settings → Privacy → Active Sessions
   → Barcha noma'lum qurilmalarni o'chiring

2️⃣ <b>2FA yoqing</b>
   Settings → Privacy &amp; Security → Two-Step Verification
   → Kuchli parol o'rnating

3️⃣ <b>Telefon raqamini yashiring</b>
   Settings → Privacy → Phone Number → Nobody

4️⃣ <b>Shubhali botlarni bloklang</b>
   Settings → Privacy → Bots &amp; Apps

5️⃣ <b>Parolingizni o'zgartiring</b>
   Kuchli, noyob parol ishlating

🆘 Telegram support: @SpamBot""",

        "ru": """🔐 <b>ЗАЩИТА TELEGRAM — Срочные шаги</b>

1️⃣ <b>Проверьте сессии</b>
   Настройки → Конфиденциальность → Активные сессии
   → Завершите все незнакомые сессии

2️⃣ <b>Включите двухфакторную аутентификацию</b>
   Настройки → Конфиденциальность → Двухэтапная проверка
   → Установите надёжный пароль

3️⃣ <b>Скройте номер телефона</b>
   Настройки → Конфиденциальность → Номер телефона → Никто

4️⃣ <b>Заблокируйте подозрительных ботов</b>
   Настройки → Конфиденциальность → Боты и приложения

5️⃣ <b>Смените пароль</b>
   Используйте сложный уникальный пароль

🆘 Поддержка Telegram: @SpamBot""",

        "en": """🔐 <b>TELEGRAM PROTECTION — Quick Steps</b>

1️⃣ <b>Check active sessions</b>
   Settings → Privacy → Active Sessions
   → Terminate all unknown devices

2️⃣ <b>Enable 2FA</b>
   Settings → Privacy &amp; Security → Two-Step Verification
   → Set a strong password

3️⃣ <b>Hide your phone number</b>
   Settings → Privacy → Phone Number → Nobody

4️⃣ <b>Block suspicious bots</b>
   Settings → Privacy → Bots &amp; Apps

5️⃣ <b>Change your password</b>
   Use a strong, unique password

🆘 Telegram support: @SpamBot""",
    },

    "password": {
        "uz": """🔑 <b>PAROL TIKLASH — Qadamlar</b>

1️⃣ <b>Birinchi navbatda o'zgartiring:</b>
   • Email parolini
   • Bank ilova parolini
   • Ijtimoiy tarmoq parollarini

2️⃣ <b>Kuchli parol qoidalari:</b>
   • Kamida 12 ta belgi
   • Katta + kichik harflar (Aa)
   • Raqamlar va maxsus belgilar (!@#)
   • Har bir sayt uchun ALOHIDA parol

3️⃣ <b>Parol menejeri ishlating:</b>
   • Bitwarden (bepul, open-source)
   • KeePassXC (offline)
   • 1Password

4️⃣ <b>Buzilganini tekshiring:</b>
   🌐 haveibeenpwned.com""",

        "ru": """🔑 <b>ВОССТАНОВЛЕНИЕ ПАРОЛЕЙ — Шаги</b>

1️⃣ <b>Срочно смените пароли:</b>
   • Электронная почта
   • Банковские приложения
   • Социальные сети

2️⃣ <b>Правила надёжного пароля:</b>
   • Минимум 12 символов
   • Заглавные + строчные буквы
   • Цифры и спецсимволы (!@#)
   • УНИКАЛЬНЫЙ для каждого сайта

3️⃣ <b>Используйте менеджер паролей:</b>
   • Bitwarden (бесплатно, open-source)
   • KeePassXC (оффлайн)
   • 1Password

4️⃣ <b>Проверьте утечку:</b>
   🌐 haveibeenpwned.com""",

        "en": """🔑 <b>PASSWORD RECOVERY — Steps</b>

1️⃣ <b>Change immediately:</b>
   • Email password
   • Banking app passwords
   • Social media passwords

2️⃣ <b>Strong password rules:</b>
   • At least 12 characters
   • Upper + lowercase letters
   • Numbers and special characters
   • UNIQUE for each website

3️⃣ <b>Use a password manager:</b>
   • Bitwarden (free, open-source)
   • KeePassXC (offline)
   • 1Password

4️⃣ <b>Check if compromised:</b>
   🌐 haveibeenpwned.com""",
    },

    "2fa": {
        "uz": """📱 <b>2FA YOQISH — Ko'rsatma</b>

<b>📱 Telegram:</b>
Settings → Privacy &amp; Security → Two-Step Verification

<b>📧 Gmail/Google:</b>
myaccount.google.com → Security → 2-Step Verification

<b>📘 Instagram:</b>
Settings → Security → Two-Factor Authentication

<b>🏦 Bank ilovalar:</b>
Ilova → Xavfsizlik → 2FA yoki Biometrik

<b>📱 Tavsiya etilgan ilovalar:</b>
• Google Authenticator
• Microsoft Authenticator
• Authy (backup bilan)

⚠️ <b>Muhim:</b> Backup kodlarni xavfsiz saqlang!""",

        "ru": """📱 <b>ВКЛЮЧЕНИЕ 2FA — Инструкция</b>

<b>📱 Telegram:</b>
Настройки → Конфиденциальность → Двухэтапная проверка

<b>📧 Gmail/Google:</b>
myaccount.google.com → Безопасность → Двухэтапная аутентификация

<b>📘 Instagram:</b>
Настройки → Безопасность → Двухфакторная аутентификация

<b>🏦 Банковские приложения:</b>
Приложение → Безопасность → 2FA или Биометрия

<b>📱 Рекомендуемые приложения:</b>
• Google Authenticator
• Microsoft Authenticator
• Authy (с резервными кодами)

⚠️ <b>Важно:</b> Сохраните резервные коды в безопасном месте!""",

        "en": """📱 <b>ENABLE 2FA — Instructions</b>

<b>📱 Telegram:</b>
Settings → Privacy &amp; Security → Two-Step Verification

<b>📧 Gmail/Google:</b>
myaccount.google.com → Security → 2-Step Verification

<b>📘 Instagram:</b>
Settings → Security → Two-Factor Authentication

<b>🏦 Banking apps:</b>
App → Security → 2FA or Biometric

<b>📱 Recommended apps:</b>
• Google Authenticator
• Microsoft Authenticator
• Authy (with backup codes)

⚠️ <b>Important:</b> Save your backup codes in a safe place!""",
    },

    "hacked": {
        "uz": """💀 <b>AKKOUNT BUZILGAN — Tezkor harakat!</b>

🚨 <b>1-qadam: Darhol (birinchi 10 daqiqa)</b>
   • Internetni uzib qo'ying
   • Bog'liq barcha parollarni o'zgartiring
   • Bankingizni xabardor qiling

🔍 <b>2-qadam: Tekshirish</b>
   • Qaysi ma'lumotlar o'g'irlangan?
   • Bank hisobi qoldiqlarini tekshiring
   • Email draftlarini ko'ring

🛡️ <b>3-qadam: Himoya tiklash</b>
   • Barcha sessiyalarni tugatting
   • 2FA yoqing barcha hisoblaringizda
   • Parollarni yangilang (parol menejeri bilan)

📞 <b>4-qadam: Xabar berish</b>
   • Telegram: @SpamBot
   • Bank firibgarligi: Bankingiz bilan bog'laning
   • Raqamli xizmatlar agentligi: 1005

🔒 <b>5-qadam: Monitoring</b>
   • Bir oy davomida bank operatsiyalarini kuzating""",

        "ru": """💀 <b>АККАУНТ ВЗЛОМАН — Срочные действия!</b>

🚨 <b>Шаг 1: Немедленно (первые 10 минут)</b>
   • Отключите интернет
   • Смените все связанные пароли
   • Уведомите банк

🔍 <b>Шаг 2: Проверка</b>
   • Какие данные были украдены?
   • Проверьте баланс банковских счетов
   • Проверьте черновики email

🛡️ <b>Шаг 3: Восстановление защиты</b>
   • Завершите все активные сессии
   • Включите 2FA на всех аккаунтах
   • Обновите пароли (через менеджер паролей)

📞 <b>Шаг 4: Сообщите о взломе</b>
   • Telegram: @SpamBot
   • Банковское мошенничество: свяжитесь с банком
   • Агентство цифровых услуг: 1005

🔒 <b>Шаг 5: Мониторинг</b>
   • Следите за банковскими операциями месяц""",

        "en": """💀 <b>ACCOUNT HACKED — Urgent Actions!</b>

🚨 <b>Step 1: Immediately (first 10 minutes)</b>
   • Disconnect from the internet
   • Change all related passwords
   • Notify your bank

🔍 <b>Step 2: Assessment</b>
   • What data was stolen?
   • Check bank account balances
   • Review email drafts

🛡️ <b>Step 3: Restore security</b>
   • Terminate all active sessions
   • Enable 2FA on all accounts
   • Update passwords (use a password manager)

📞 <b>Step 4: Report</b>
   • Telegram: @SpamBot
   • Banking fraud: Contact your bank
   • Cybercrime: Report to local authorities

🔒 <b>Step 5: Monitor</b>
   • Watch bank transactions for a month""",
    },

    "bank": {
        "uz": """🏦 <b>BANK KARTA TO'XTATISH</b>

⚡ <b>ZUDLIK BILAN:</b>

1️⃣ <b>Mobil ilova orqali:</b>
   Ilova → Karta → Bloklash

2️⃣ <b>Bank qo'ng'irog'i:</b>
   (Kartaning orqa tomonidagi raqam)

3️⃣ <b>Internet-banking:</b>
   Karta → Bloklash funksiyasi

🇺🇿 <b>O'zbekiston banklari:</b>
• Kapitalbank: +998 71 200-33-22
• Hamkorbank: 1200
• Asakabank: 1212
• Ipak Yo'li: 1310
• Uzcard: 1234

⚠️ <b>Bloklangandan keyin:</b>
• Yangi karta so'rang
• Avtomatik to'lovlarni yangilang""",

        "ru": """🏦 <b>БЛОКИРОВКА БАНКОВСКОЙ КАРТЫ</b>

⚡ <b>НЕМЕДЛЕННО:</b>

1️⃣ <b>Через мобильное приложение:</b>
   Приложение → Карта → Заблокировать

2️⃣ <b>Позвоните в банк:</b>
   (Номер на обороте карты)

3️⃣ <b>Через интернет-банкинг:</b>
   Карта → Функция блокировки

🇺🇿 <b>Банки Узбекистана:</b>
• Kapitalbank: +998 71 200-33-22
• Hamkorbank: 1200
• Asakabank: 1212
• Ipak Yo'li: 1310
• Uzcard: 1234

⚠️ <b>После блокировки:</b>
• Закажите новую карту
• Обновите автоплатежи""",

        "en": """🏦 <b>BLOCK BANK CARD</b>

⚡ <b>IMMEDIATELY:</b>

1️⃣ <b>Via mobile app:</b>
   App → Card → Block

2️⃣ <b>Call your bank:</b>
   (Number on the back of your card)

3️⃣ <b>Via online banking:</b>
   Card → Block card

🇺🇿 <b>Uzbekistan banks:</b>
• Kapitalbank: +998 71 200-33-22
• Hamkorbank: 1200
• Asakabank: 1212
• Ipak Yo'li: 1310
• Uzcard: 1234

⚠️ <b>After blocking:</b>
• Request a new card
• Update automatic payments""",
    },
}

# Inline keyboard tugmalar (3 tilda)
BACK_LABELS = {"uz": "◀️ Orqaga", "ru": "◀️ Назад", "en": "◀️ Back"}
HOME_LABELS = {"uz": "🏠 Bosh menyu", "ru": "🏠 Главное меню", "en": "🏠 Main Menu"}
NOT_FOUND  = {"uz": "❌ Ko'rsatma topilmadi.", "ru": "❌ Инструкция не найдена.", "en": "❌ Guide not found."}


@router.message(F.text.in_(["⚠️ Meni buzishdi!", "⚠️ Меня взломали!", "⚠️ I Got Hacked!"]))
async def emergency_menu(message: Message, state: FSMContext, lang: str):
    await state.clear()
    await message.answer(
        t(lang, "emergency_title"),
        reply_markup=get_emergency_keyboard(lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("emergency:"))
async def show_emergency_guide(callback: CallbackQuery, lang: str):
    emergency_type = callback.data.split(":")[1]

    if emergency_type == "menu":
        await callback.message.edit_text(
            t(lang, "emergency_title"),
            reply_markup=get_emergency_keyboard(lang),
            parse_mode="HTML",
        )
        await callback.answer()
        return

    guide_dict = EMERGENCY_GUIDES.get(emergency_type)
    if guide_dict:
        guide = guide_dict.get(lang, guide_dict.get("uz", NOT_FOUND["uz"]))
    else:
        guide = NOT_FOUND.get(lang, NOT_FOUND["uz"])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=BACK_LABELS.get(lang, "◀️"), callback_data="emergency:menu")],
        [InlineKeyboardButton(text=HOME_LABELS.get(lang, "🏠"), callback_data="go:home")],
    ])

    await callback.message.edit_text(guide, parse_mode="HTML", reply_markup=keyboard)
    await callback.answer()
