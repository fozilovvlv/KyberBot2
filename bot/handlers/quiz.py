"""
CyberMind Uz — Quiz Handler
Adaptiv test tizimi
"""
import random
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.states.states import QuizSession
from bot.keyboards.keyboards import (
    get_quiz_difficulty_keyboard, get_quiz_answer_keyboard,
    get_main_menu, get_back_keyboard
)
from bot.middlewares.i18n_middleware import t
from database.repositories.quiz_repo import QuizRepository
from database.repositories.user_repo import UserRepository
from bot.services.gamification_service import GamificationService

router = Router()

TOPICS = [
    {"id": "phishing", "emoji": "🎣", "name_uz": "Phishing", "name_ru": "Фишинг", "name_en": "Phishing"},
    {"id": "password", "emoji": "🔐", "name_uz": "Parol xavfsizligi", "name_ru": "Безопасность паролей", "name_en": "Password Security"},
    {"id": "social_engineering", "emoji": "🎭", "name_uz": "Ijtimoiy muhandislik", "name_ru": "Социальная инженерия", "name_en": "Social Engineering"},
    {"id": "malware", "emoji": "🦠", "name_uz": "Malware / Virus", "name_ru": "Вредоносное ПО", "name_en": "Malware"},
    {"id": "telegram_security", "emoji": "✈️", "name_uz": "Telegram xavfsizligi", "name_ru": "Безопасность Telegram", "name_en": "Telegram Security"},
    {"id": "crypto_scam", "emoji": "💰", "name_uz": "Kripto firibgarligi", "name_ru": "Крипто мошенничество", "name_en": "Crypto Scam"},
    {"id": "public_wifi", "emoji": "📶", "name_uz": "Ommaviy WiFi xavflari", "name_ru": "Опасности Wi-Fi", "name_en": "Public WiFi Risks"},
    {"id": "deepfake", "emoji": "🤖", "name_uz": "Deepfake / AI firib", "name_ru": "Дипфейк / AI мошенничество", "name_en": "Deepfake Fraud"},
    {"id": "ransomware", "emoji": "🔒", "name_uz": "Ransomware", "name_ru": "Шифровальщики", "name_en": "Ransomware"},
    {"id": "browser_privacy", "emoji": "🌐", "name_uz": "Brauzer maxfiyligi", "name_ru": "Конфиденциальность", "name_en": "Browser Privacy"},
]


@router.message(F.text.in_(["📝 Testlar", "📝 Тесты", "📝 Quizzes"]))
async def show_quiz_topics(message: Message, state: FSMContext, lang: str):
    """Mavzu tanlash"""
    await state.set_state(QuizSession.choosing_topic)

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    for topic in TOPICS:
        name = topic.get(f"name_{lang}", topic["name_uz"])
        buttons.append([InlineKeyboardButton(
            text=f"{topic['emoji']} {name}",
            callback_data=f"quiz_topic:{topic['id']}"
        )])
    buttons.append([InlineKeyboardButton(
        text=t(lang, "random_topic"), callback_data="quiz_topic:random"
    )])
    buttons.append([InlineKeyboardButton(
        text=t(lang, "btn_back"), callback_data="go:home"
    )])

    await message.answer(
        t(lang, "quiz_choose_topic"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("quiz_topic:"))
async def choose_topic(callback: CallbackQuery, state: FSMContext, lang: str):
    topic_id = callback.data.split(":")[1]

    if topic_id == "random":
        topic = random.choice(TOPICS)
        topic_id = topic["id"]
    else:
        topic = next((t for t in TOPICS if t["id"] == topic_id), TOPICS[0])

    topic_name = topic.get(f"name_{lang}", topic["name_uz"])

    await state.update_data(topic=topic_id, topic_name=topic_name)
    await state.set_state(QuizSession.choosing_difficulty)

    await callback.message.edit_text(
        f"{t(lang, 'topic_label')}: <b>{topic['emoji']} {topic_name}</b>\n\n" +
        t(lang, "quiz_choose_difficulty"),
        reply_markup=get_quiz_difficulty_keyboard(lang),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("diff:"))
async def choose_difficulty(callback: CallbackQuery, state: FSMContext,
                             lang: str, db_session):
    difficulty = callback.data.split(":")[1]
    data = await state.get_data()
    topic = data.get("topic", "phishing")
    topic_name = data.get("topic_name", "Phishing")

    quiz_repo = QuizRepository(db_session)
    questions = await quiz_repo.get_random_questions(topic, difficulty, count=10)

    if not questions:
        # DB bo'sh — builtin savollar
        questions = _get_builtin_questions(topic, difficulty)

    if not questions:
        await callback.message.edit_text(
            t(lang, "quiz_no_questions"),
        )
        return

    await state.update_data(
        questions=[q.id if hasattr(q, 'id') else i for i, q in enumerate(questions)],
        questions_data=[{
            "id": i,
            "q": getattr(q, f"question_{lang}", None) or getattr(q, "question_uz", str(q)),
            "opts": getattr(q, f"options_{lang}", None) or getattr(q, "options_uz", ["A", "B", "C", "D"]),
            "correct": getattr(q, "correct_answer", 0),
            "exp": getattr(q, f"explanation_{lang}", None) or getattr(q, "explanation_uz", "") or "",
        } for i, q in enumerate(questions)],
        current=0,
        correct=0,
        difficulty=difficulty,
        topic=topic,
        topic_name=topic_name,
        start_time=__import__("time").time(),
    )
    await state.set_state(QuizSession.answering)

    await callback.message.edit_text(
        t(lang, "quiz_starting",
          topic_name=topic_name, difficulty=difficulty.title(),
          count=len(questions)),
    )
    await callback.answer()
    await send_next_question(callback.message, state, lang)


async def send_next_question(message, state: FSMContext, lang: str):
    """Keyingi savolni yuborish"""
    data = await state.get_data()
    current = data.get("current", 0)
    questions_data = data.get("questions_data", [])

    if current >= len(questions_data):
        await finish_quiz(message, state, lang)
        return

    q = questions_data[current]
    total = len(questions_data)

    await message.answer(
        t(lang, "quiz_question",
          current=current + 1,
          total=total,
          topic=data.get("topic_name", "Quiz"),
          question=q["q"],
          time=30, xp=10),
        reply_markup=get_quiz_answer_keyboard(q["opts"], q["id"]),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("quiz_ans:"))
async def handle_answer(callback: CallbackQuery, state: FSMContext,
                         lang: str, db_session):
    parts = callback.data.split(":")
    q_id = int(parts[1])
    chosen = int(parts[2])

    data = await state.get_data()
    questions_data = data.get("questions_data", [])
    current = data.get("current", 0)
    correct_count = data.get("correct", 0)

    if current >= len(questions_data):
        await callback.answer()
        return

    q = questions_data[current]
    is_correct = chosen == q["correct"]

    if is_correct:
        correct_count += 1
        xp = 10
        feedback = t(lang, "quiz_correct", xp=xp,
                     explanation=q.get("exp", "") or "✅")
    else:
        correct_option = q["opts"][q["correct"]] if q["opts"] else "?"
        feedback = t(lang, "quiz_wrong",
                     correct=correct_option,
                     explanation=q.get("exp", "") or t(lang, "quiz_see_explanation"))

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(feedback, parse_mode="HTML")
    await callback.answer("✅" if is_correct else "❌")

    # Keyingi savol
    await state.update_data(current=current + 1, correct=correct_count)
    await send_next_question(callback.message, state, lang)


async def finish_quiz(message, state: FSMContext, lang: str):
    """Quiz tugashi"""
    import time
    data = await state.get_data()
    total = len(data.get("questions_data", []))
    correct = data.get("correct", 0)
    score = int(correct / total * 100) if total else 0
    difficulty = data.get("difficulty", "medium")
    time_spent = int(time.time() - data.get("start_time", time.time()))

    # XP
    xp = max(1, int(10 * (score / 100) * (1.5 if difficulty == "hard" else 1.0)))

    # Progress bar
    filled = int(score / 100 * 10)
    bar_char = "🟩" if score >= 70 else "🟨" if score >= 40 else "🟥"
    bar = bar_char * filled + "⬜" * (10 - filled) + f" {score}%"

    verdicts = {
        "excellent": t(lang, "verdict_excellent"),
        "good": t(lang, "verdict_good"),
        "average": t(lang, "verdict_average"),
        "retry": t(lang, "verdict_retry"),
    }
    verdict = (
        verdicts["excellent"] if score >= 80
        else verdicts["good"] if score >= 60
        else verdicts["average"] if score >= 40
        else verdicts["retry"]
    )

    await message.answer(
        t(lang, "quiz_result",
          bar=bar, correct=correct, total=total,
          score=score, xp=xp, verdict=verdict),
        reply_markup=get_main_menu(lang),
        parse_mode="HTML",
    )
    await state.clear()


def _get_builtin_questions(topic: str, difficulty: str) -> list:
    """DB bo'sh bo'lganda built-in savollar"""
    from types import SimpleNamespace
    builtin = {
        "phishing": [
            SimpleNamespace(
                id=1, question_uz="Phishing nima?",
                question_ru="Что такое фишинг?", question_en="What is phishing?",
                options_uz=["Fishing sport", "Soxta email/link orqali ma'lumot o'g'irlash",
                            "Virus turi", "Shifrlash metodi"],
                options_ru=["Рыбалка", "Кража данных через поддельные письма",
                            "Тип вируса", "Метод шифрования"],
                options_en=["Fishing sport", "Stealing data through fake emails/links",
                            "Type of virus", "Encryption method"],
                correct_answer=1,
                explanation_uz="Phishing — soxta email, link yoki saytlar orqali foydalanuvchi ma'lumotlarini o'g'irlash.",
                explanation_ru="Фишинг — кража данных через поддельные письма и сайты.",
                explanation_en="Phishing is stealing credentials through fake emails and websites.",
            ),
            SimpleNamespace(
                id=2, question_uz="Phishing emailini qanday aniqlash mumkin?",
                question_ru="Как распознать фишинговое письмо?",
                question_en="How to detect a phishing email?",
                options_uz=["Jo'natuvchi emailini tekshirish", "Rasmga qarash",
                            "Xat uzunligiga qarab", "Sana bo'yicha"],
                options_ru=["Проверить адрес отправителя", "Посмотреть картинку",
                            "По длине письма", "По дате"],
                options_en=["Check sender email", "Look at the image",
                            "By letter length", "By date"],
                correct_answer=0,
                explanation_uz="Doim jo'natuvchi email manzilini tekshiring — soxta domenlar ishlatiladi.",
                explanation_ru="Всегда проверяйте адрес отправителя.",
                explanation_en="Always check the sender's email address for fake domains.",
            ),
        ],
        "password": [
            SimpleNamespace(
                id=10, question_uz="Kuchli parol uchun minimal uzunlik qancha?",
                question_ru="Минимальная длина надёжного пароля?",
                question_en="Minimum length for a strong password?",
                options_uz=["6 ta belgi", "8 ta belgi", "12 ta belgi", "4 ta belgi"],
                options_ru=["6 символов", "8 символов", "12 символов", "4 символа"],
                options_en=["6 characters", "8 characters", "12 characters", "4 characters"],
                correct_answer=2,
                explanation_uz="Xavfsizlik ekspertlari kamida 12 ta belgili parol tavsiya qilishadi.",
                explanation_ru="Эксперты рекомендуют минимум 12 символов.",
                explanation_en="Security experts recommend at least 12 characters.",
            ),
        ],
    }
    return builtin.get(topic, builtin.get("phishing", []))
