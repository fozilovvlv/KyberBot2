"""
CyberMind Uz — Lessons Handler
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.keyboards import get_lesson_keyboard, get_main_menu
from bot.middlewares.i18n_middleware import t
from database.repositories.quiz_repo import QuizRepository
from database.repositories.user_repo import UserRepository

router = Router()

BUILTIN_LESSONS = [
    {
        "id": 1, "topic": "phishing", "emoji": "🎣", "difficulty": "beginner",
        "title_uz": "Phishing nima?", "title_ru": "Что такое фишинг?", "title_en": "What is Phishing?",
        "xp_reward": 20, "read_time_minutes": 5,
        "content_uz": """🎣 <b>Phishing — Raqamli Aldov</b>

Phishing — bu kiberjinoyatchilar tomonidan qo'llaniladigan aldov usuli bo'lib, ular soxta email, xabar yoki saytlar orqali sizning maxfiy ma'lumotlaringizni o'g'irlashga harakat qilishadi.

<b>🔴 Asosiy belgilar:</b>
• Shoshilinch chaqiriq ("Hozir kiring!", "Akkauntingiz blok!")
• Soxta jo'natuvchi manzili (support@t3legram.com)
• Noto'g'ri yozilgan domenlar (paypa1.com)
• Maxfiy ma'lumot so'rash

<b>🟢 Himoya usullari:</b>
• Havolalarni bosishdan oldin URI ni tekshiring
• Shubhali xabarlarni o'chirish
• 2FA yoqish
• Parolni hech kimga bermaslik

<b>💡 Esda qolsin:</b>
Hech qanday bank, Telegram yoki Google SMS yoki email orqali parolingizni so'ramaydi!""",
        "content_ru": """🎣 <b>Фишинг — Цифровое Мошенничество</b>

Фишинг — это метод кибермошенничества, при котором злоумышленники используют поддельные письма, сообщения или сайты для кражи ваших данных.

<b>🔴 Основные признаки:</b>
• Срочные призывы ("Войдите сейчас!", "Аккаунт заблокирован!")
• Поддельный адрес отправителя
• Неправильные домены (paypa1.com)
• Запрос конфиденциальных данных

<b>🟢 Способы защиты:</b>
• Проверяйте URL перед кликом
• Удаляйте подозрительные письма
• Включите 2FA
• Никому не давайте пароли

<b>💡 Запомните:</b>
Ни один банк, Telegram или Google не запросит пароль по SMS!""",
        "content_en": """🎣 <b>Phishing — Digital Deception</b>

Phishing is a cybercrime method where attackers use fake emails, messages, or websites to steal your credentials.

<b>🔴 Key red flags:</b>
• Urgent calls to action ("Login now!", "Account suspended!")
• Fake sender addresses
• Misspelled domains (paypa1.com)
• Requests for personal info

<b>🟢 Protection methods:</b>
• Verify URLs before clicking
• Delete suspicious messages
• Enable 2FA
• Never share passwords

<b>💡 Remember:</b>
No bank, Telegram, or Google will ever ask for your password via SMS!""",
    },
    {
        "id": 2, "topic": "password", "emoji": "🔐", "difficulty": "beginner",
        "title_uz": "Kuchli Parol Yaratish", "title_ru": "Создание Надёжного Пароля", "title_en": "Creating Strong Passwords",
        "xp_reward": 20, "read_time_minutes": 4,
        "content_uz": """🔐 <b>Kuchli Parol Yaratish Siri</b>

Zaif parol — kiberhujumlarning asosiy sababi.

<b>❌ Yomon parollar:</b>
• 123456, qwerty, password
• Tug'ilgan sanangiz (19990101)
• Ismingiz (abdulloh2005)

<b>✅ Kuchli parol qoidalari:</b>
• Kamida 12 ta belgi
• Katta + kichik harflar (Aa)
• Raqamlar (0-9)
• Maxsus belgilar (!@#$%)
• Har sayt uchun alohida parol

<b>💡 Usul: Dassphrase</b>
3-4 ta so'z + raqam = kuchli parol
Misol: "Olma-Shaftoli#2026" ✅

<b>🛠️ Parol menejerlari:</b>
• Bitwarden (bepul)
• KeePassXC (offline, bepul)
• 1Password""",
        "content_ru": """🔐 <b>Секрет Надёжного Пароля</b>

Слабый пароль — главная причина взломов.

<b>❌ Плохие пароли:</b>
• 123456, qwerty, password
• Дата рождения (19990101)
• Ваше имя (abdulloh2005)

<b>✅ Правила сильного пароля:</b>
• Минимум 12 символов
• Заглавные + строчные буквы
• Цифры (0-9)
• Специальные символы (!@#$%)
• Уникальный для каждого сайта

<b>💡 Метод: Парольная фраза</b>
3-4 слова + цифра = надёжный пароль
Пример: "Яблоко-Персик#2026" ✅

<b>🛠️ Менеджеры паролей:</b>
• Bitwarden (бесплатно)
• KeePassXC (оффлайн, бесплатно)""",
        "content_en": """🔐 <b>The Secret to Strong Passwords</b>

A weak password is the #1 reason for account breaches.

<b>❌ Bad passwords:</b>
• 123456, qwerty, password
• Your birthday (19990101)
• Your name (john2005)

<b>✅ Strong password rules:</b>
• At least 12 characters
• Uppercase + lowercase letters
• Numbers (0-9)
• Special symbols (!@#$%)
• Unique for each site

<b>💡 Method: Passphrase</b>
3-4 random words + number = strong password
Example: "Apple-Peach#2026" ✅

<b>🛠️ Password managers:</b>
• Bitwarden (free)
• KeePassXC (offline, free)
• 1Password""",
    },
]


@router.message(F.text.in_(["📚 Darslar", "📚 Уроки", "📚 Lessons"]))
async def show_lessons(message: Message, lang: str, db_session):
    """Darslar ro'yxati"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons = []
    for lesson in BUILTIN_LESSONS:
        title = lesson.get(f"title_{lang}", lesson["title_uz"])
        buttons.append([InlineKeyboardButton(
            text=f"{lesson['emoji']} {title}",
            callback_data=f"lesson:{lesson['id']}"
        )])
    buttons.append([InlineKeyboardButton(
        text=t(lang, "btn_back"), callback_data="go:home"
    )])

    await message.answer(
        t(lang, "lessons_menu"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("lesson:"))
async def show_lesson(callback: CallbackQuery, lang: str, db_session):
    lesson_id = int(callback.data.split(":")[1])

    lesson = next((l for l in BUILTIN_LESSONS if l["id"] == lesson_id), None)
    if not lesson:
        await callback.answer("❌ Dars topilmadi.")
        return

    content = lesson.get(f"content_{lang}", lesson["content_uz"])
    title = lesson.get(f"title_{lang}", lesson["title_uz"])

    await callback.message.edit_text(
        f"{lesson['emoji']} <b>{title}</b>\n\n{content}\n\n"
        f"{t(lang, 'lesson_read_time', minutes=lesson['read_time_minutes'], xp=lesson['xp_reward'])}",
        reply_markup=get_lesson_keyboard(lesson_id, lang),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("lesson_done:"))
async def complete_lesson(callback: CallbackQuery, lang: str, db_session):
    lesson_id = int(callback.data.split(":")[1])
    lesson = next((l for l in BUILTIN_LESSONS if l["id"] == lesson_id), None)
    xp = lesson["xp_reward"] if lesson else 20

    user_repo = UserRepository(db_session)
    await user_repo.add_xp(
        callback.from_user.id, xp, t(lang, "xp_activity_lesson"), "lesson"
    )

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        t(lang, "lesson_complete", xp=xp),
        parse_mode="HTML",
    )
    await callback.answer(f"✅ +{xp} XP!")


@router.callback_query(F.data == "go:lessons")
async def back_to_lessons(callback: CallbackQuery, lang: str, db_session):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    for lesson in BUILTIN_LESSONS:
        title = lesson.get(f"title_{lang}", lesson["title_uz"])
        buttons.append([InlineKeyboardButton(
            text=f"{lesson['emoji']} {title}",
            callback_data=f"lesson:{lesson['id']}"
        )])
    buttons.append([InlineKeyboardButton(
        text=t(lang, "btn_back"), callback_data="go:home"
    )])

    await callback.message.edit_text(
        t(lang, "lessons_menu"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        parse_mode="HTML",
    )
    await callback.answer()
