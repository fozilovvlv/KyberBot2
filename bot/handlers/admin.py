"""
CyberMind Uz — Admin Handler
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from bot.states.states import AdminPanel
from bot.keyboards.keyboards import get_admin_keyboard, get_confirm_keyboard, get_main_menu
from bot.middlewares.i18n_middleware import t
from bot.config import config
from database.repositories.user_repo import UserRepository

router = Router()


def is_admin(user_id: int) -> bool:
    return config.is_admin(user_id)


@router.message(Command("admin"))
async def admin_command(message: Message, state: FSMContext, lang: str, db_session):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q.")
        return

    user_repo = UserRepository(db_session)
    total_users = await user_repo.get_total_users()

    from sqlalchemy import select, func
    from database.models.education import Question
    q_result = await db_session.execute(select(func.count(Question.id)))
    total_questions = q_result.scalar() or 0

    await state.set_state(AdminPanel.main)
    await message.answer(
        t(lang, "admin_menu", users=total_users, questions=total_questions),
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery, db_session):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return

    user_repo = UserRepository(db_session)
    total = await user_repo.get_total_users()

    from sqlalchemy import select, func
    from database.models.education import QuizResult
    from database.models.security_models import PasswordCheck, LinkCheck

    quiz_count = (await db_session.execute(select(func.count(QuizResult.id)))).scalar() or 0
    pw_count = (await db_session.execute(select(func.count(PasswordCheck.id)))).scalar() or 0
    link_count = (await db_session.execute(select(func.count(LinkCheck.id)))).scalar() or 0

    await callback.message.edit_text(
        f"📊 <b>Statistika</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{total:,}</b>\n"
        f"📝 Bajarilgan testlar: <b>{quiz_count:,}</b>\n"
        f"🔐 Parol tekshiruvlar: <b>{pw_count:,}</b>\n"
        f"🔗 Link tekshiruvlar: <b>{link_count:,}</b>",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext, lang: str):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return

    await state.set_state(AdminPanel.broadcast_input)
    await callback.message.edit_text(
        t(lang, "admin_broadcast_prompt"),
    )
    await callback.answer()


@router.message(AdminPanel.broadcast_input)
async def admin_broadcast_input(message: Message, state: FSMContext,
                                lang: str, db_session):
    if not is_admin(message.from_user.id):
        return

    text = message.text or ""
    if len(text) < 5:
        await message.answer("❌ Xabar juda qisqa.")
        return

    user_repo = UserRepository(db_session)
    total = await user_repo.get_total_users()

    await state.update_data(broadcast_text=text)
    await state.set_state(AdminPanel.broadcast_confirm)

    await message.answer(
        t(lang, "admin_broadcast_confirm", count=total),
        reply_markup=get_confirm_keyboard(lang, "broadcast:yes", "broadcast:no"),
    )


@router.callback_query(F.data == "broadcast:yes")
async def admin_broadcast_send(callback: CallbackQuery, state: FSMContext,
                                lang: str, db_session):
    if not is_admin(callback.from_user.id):
        return

    data = await state.get_data()
    text = data.get("broadcast_text", "")

    from sqlalchemy import select
    from database.models.user import User

    result = await db_session.execute(
        select(User).where(User.is_active == True, User.is_banned == False)
    )
    users = result.scalars().all()

    success = 0
    failed = 0

    for user in users:
        try:
            await callback.bot.send_message(
                user.id, text, parse_mode="HTML"
            )
            success += 1
        except Exception:
            failed += 1

    await callback.message.edit_text(
        t(lang, "admin_broadcast_done", success=success, failed=failed),
    )
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "broadcast:no")
async def admin_broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.")
    await callback.answer()


@router.callback_query(F.data == "admin:users")
async def admin_users(callback: CallbackQuery, db_session):
    if not is_admin(callback.from_user.id):
        return

    user_repo = UserRepository(db_session)
    top = await user_repo.get_leaderboard(limit=5)

    lines = []
    for user, xp_rec in top:
        lines.append(f"• {user.full_name} — {xp_rec.total_xp} XP")

    await callback.message.edit_text(
        f"👥 <b>Top foydalanuvchilar:</b>\n\n" + "\n".join(lines),
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()
