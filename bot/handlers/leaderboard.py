"""
CyberMind Uz — Leaderboard & Achievements Handler
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.keyboards import get_main_menu
from bot.middlewares.i18n_middleware import t
from database.repositories.user_repo import UserRepository

router = Router()

MEDALS = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


@router.message(F.text.in_(["🏆 Reyting", "🏆 Рейтинг", "🏆 Leaderboard"]))
async def show_leaderboard(message: Message, lang: str, db_session):
    """TOP-10 reyting"""
    user_repo = UserRepository(db_session)
    top_users = await user_repo.get_leaderboard(limit=10)
    user_rank = await user_repo.get_user_rank(message.from_user.id)
    user_xp_record = await user_repo.get_xp(message.from_user.id)
    user_xp = user_xp_record.total_xp if user_xp_record else 0

    from bot.config import config

    entries = []
    for i, row in enumerate(top_users):
        user, xp_rec = row
        medal = MEDALS[i] if i < len(MEDALS) else f"{i+1}."
        rank_info = config.get_rank(xp_rec.total_xp)
        name = user.full_name[:20]
        entries.append(
            f"{medal} <b>{name}</b> — {xp_rec.total_xp:,} XP {rank_info['emoji']}"
        )

    empty_text = {"uz": "Hali reytingda hech kim yo'q.", "ru": "Рейтинг пока пуст.", "en": "No one in the leaderboard yet."}
    entries_text = "\n".join(entries) if entries else empty_text.get(lang, empty_text["uz"])

    await message.answer(
        t(lang, "leaderboard_title",
          entries=entries_text,
          rank=user_rank,
          xp=user_xp),
        parse_mode="HTML",
    )


@router.message(F.text.in_(["🎖️ Yutuqlar", "🎖️ Достижения", "🎖️ Achievements"]))
async def show_achievements(message: Message, lang: str, db_session):
    """Yutuqlar"""
    ACHIEVEMENTS_LIST = [
        ("🎯", {"uz": "Birinchi Test",      "ru": "Первый Тест",       "en": "First Quiz"},
               {"uz": "Birinchi testni tugatdingiz", "ru": "Прошли первый тест", "en": "Completed first quiz"}),
        ("📝", {"uz": "Test Ustasi",        "ru": "Мастер Тестов",     "en": "Quiz Master"},
               {"uz": "10 ta test bajardingiz",     "ru": "Прошли 10 тестов",  "en": "Completed 10 quizzes"}),
        ("🏆", {"uz": "Quiz Champion",      "ru": "Чемпион",          "en": "Quiz Champion"},
               {"uz": "50 ta test bajardingiz",     "ru": "Прошли 50 тестов",  "en": "Completed 50 quizzes"}),
        ("⭐", {"uz": "Mukammal Natija",    "ru": "Идеальный Результат","en": "Perfect Score"},
               {"uz": "100% ball oldingiz",         "ru": "Набрали 100%",      "en": "Scored 100%"}),
        ("🔥", {"uz": "Haftalik Streak",    "ru": "Недельная Серия",  "en": "Weekly Streak"},
               {"uz": "7 kun ketma-ket",            "ru": "7 дней подряд",    "en": "7 days in a row"}),
        ("💎", {"uz": "Oylik Streak",       "ru": "Месячная Серия",   "en": "Monthly Streak"},
               {"uz": "30 kun ketma-ket",           "ru": "30 дней подряд",   "en": "30 days in a row"}),
        ("📚", {"uz": "Talaba",             "ru": "Студент",          "en": "Student"},
               {"uz": "Birinchi darsni tugatdingiz","ru": "Завершили первый урок","en": "Completed first lesson"}),
        ("⚡", {"uz": "1000 XP Club",      "ru": "Клуб 1000 XP",     "en": "1000 XP Club"},
               {"uz": "1000 XP to'pladingiz",       "ru": "Набрали 1000 XP",   "en": "Earned 1000 XP"}),
        ("🌟", {"uz": "Elite",             "ru": "Элита",            "en": "Elite"},
               {"uz": "5000 XP to'pladingiz",       "ru": "Набрали 5000 XP",   "en": "Earned 5000 XP"}),
        ("🔐", {"uz": "Parol Mutaxassisi", "ru": "Эксперт Паролей",  "en": "Password Expert"},
               {"uz": "50 ta parol tekshirdingiz",  "ru": "Проверили 50 паролей","en": "Checked 50 passwords"}),
        ("🌐", {"uz": "Link Hunter",       "ru": "Охотник Ссылок",   "en": "Link Hunter"},
               {"uz": "100 ta link tekshirdingiz",  "ru": "Проверили 100 ссылок","en": "Checked 100 links"}),
        ("🎭", {"uz": "Scam Detector",     "ru": "Детектор Мошенников","en": "Scam Detector"},
               {"uz": "20 ta scam aniqladingiz",    "ru": "Выявили 20 мошенников","en": "Detected 20 scams"}),
    ]

    entries = []
    for emoji, names, descs in ACHIEVEMENTS_LIST:
        name = names.get(lang, names["uz"])
        desc = descs.get(lang, descs["uz"])
        entries.append(f"🔒 {emoji} <b>{name}</b>\n   <i>{desc}</i>")

    entries_text = "\n\n".join(entries[:8])

    await message.answer(
        t(lang, "achievements_title",
          earned=0, total=len(ACHIEVEMENTS_LIST),
          entries=entries_text),
        parse_mode="HTML",
    )


@router.message(F.text.in_(["🎮 Cyber Arena", "🎮 Кибер Арена"]))
async def cyber_arena(message: Message, lang: str):
    """Cyber Arena — Mini App orqali ochiladi"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from bot.config import config

    arena_labels = {
        "uz": ("🚀 Cyber Arena ochish", "📝 Oddiy Test o'ynash"),
        "ru": ("🚀 Открыть Cyber Arena", "📝 Сыграть в тест"),
        "en": ("🚀 Open Cyber Arena",   "📝 Play a quick quiz"),
    }
    arena_open, arena_quiz = arena_labels.get(lang, arena_labels["uz"])
    arena_text = {
        "uz": "🎮 <b>Cyber Arena</b>\n\n⚔️ Cyber hujumlarni simulatsiya qiling!\n🏆 Top o'yinchilarga maxsus XP mukofotlari\n🔥 Har kuni yangi challenge!\n\n👇 Tanlang:",
        "ru": "🎮 <b>Cyber Arena</b>\n\n⚔️ Симулируйте кибератаки!\n🏆 Лучшим игрокам — бонусный XP\n🔥 Новый вызов каждый день!\n\n👇 Выберите:",
        "en": "🎮 <b>Cyber Arena</b>\n\n⚔️ Simulate cyber attacks!\n🏆 Top players earn bonus XP\n🔥 New challenge every day!\n\n👇 Choose:",
    }
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=arena_open,
            web_app={"url": config.webapp_url + "/arena"}
        )],
        [InlineKeyboardButton(
            text=arena_quiz,
            callback_data="quiz_topic:random"
        )],
    ])

    await message.answer(
        arena_text.get(lang, arena_text["uz"]),
        reply_markup=keyboard,
        parse_mode="HTML",
    )
