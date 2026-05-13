"""
CyberMind Uz — Bot Main Entry Point (FIXED)
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from loguru import logger

from bot.config import config
from database.base import init_db

# Handlers — to'g'ridan-to'g'ri import
from bot.handlers import start
from bot.handlers import password_analyzer
from bot.handlers import qr_analyzer
from bot.handlers import link_analyzer
from bot.handlers import apk_analyzer
from bot.handlers import scam_detector
from bot.handlers import quiz
from bot.handlers import lessons
from bot.handlers import phishing_simulator
from bot.handlers import cyber_emergency
from bot.handlers import leaderboard
from bot.handlers import settings
from bot.handlers import admin

# Middlewares
from bot.middlewares.db_middleware import DbSessionMiddleware
from bot.middlewares.auth_middleware import AuthMiddleware
from bot.middlewares.i18n_middleware import I18nMiddleware
from bot.middlewares.rate_limit_middleware import RateLimitMiddleware


async def main():
    logger.info("🚀 CyberMind Uz Bot ishga tushmoqda...")
    logger.info(f"📊 Environment: {config.environment}")

    # DB jadvallarini yaratish
    await init_db()
    logger.info("✅ Database tayyor (SQLite)")

    # Bot
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # ── Middlewares ─────────────────────────────────────
    dp.update.middleware(DbSessionMiddleware())
    dp.update.middleware(AuthMiddleware())
    dp.update.middleware(I18nMiddleware())
    dp.update.middleware(RateLimitMiddleware())

    # ── Routers ─────────────────────────────────────────
    dp.include_router(start.router)
    dp.include_router(password_analyzer.router)
    dp.include_router(qr_analyzer.router)
    dp.include_router(link_analyzer.router)
    dp.include_router(apk_analyzer.router)
    dp.include_router(scam_detector.router)
    dp.include_router(quiz.router)
    dp.include_router(lessons.router)
    dp.include_router(phishing_simulator.router)
    dp.include_router(cyber_emergency.router)
    dp.include_router(leaderboard.router)
    dp.include_router(settings.router)
    dp.include_router(admin.router)

    # Bot ma'lumoti
    try:
        bot_info = await bot.get_me()
        logger.info(f"✅ Bot: @{bot_info.username} (ID: {bot_info.id})")
        logger.info(f"👑 Admin IDs: {config.admin_ids}")
        logger.info(f"🌐 WebApp URL: {config.webapp_url}")
    except Exception as e:
        logger.error(f"❌ Bot token xato: {e}")
        return

    logger.info("⏳ Polling boshlandi... Ctrl+C bilan to'xtatish")

    await dp.start_polling(
        bot,
        allowed_updates=dp.resolve_used_update_types(),
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot to'xtatildi.")
