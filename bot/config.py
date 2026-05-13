"""
CyberMind Uz — Bot Configuration
Barcha sozlamalar bitta joyda
"""
import os
from dataclasses import dataclass, field
from typing import List
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # ── Bot ────────────────────────────────────────────────
    bot_token: str = os.getenv("BOT_TOKEN", "")
    bot_username: str = os.getenv("BOT_USERNAME", "CyberMindUzBot")
    admin_ids: List[int] = field(default_factory=lambda: [
        int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()
    ])

    # ── Database ───────────────────────────────────────────
    database_url: str = os.getenv(
        "DATABASE_URL", "sqlite+aiosqlite:///./cybermind.db"
    )

    # ── Redis ──────────────────────────────────────────────
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # ── API ────────────────────────────────────────────────
    api_secret_key: str = os.getenv("API_SECRET_KEY", "cybermind-secret")
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("PORT", os.getenv("API_PORT", "8080")))
    webapp_url: str = os.getenv("WEBAPP_URL", "https://your-app.vercel.app")

    # ── Security ───────────────────────────────────────────
    jwt_secret: str = os.getenv("JWT_SECRET", "jwt-secret")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

    # ── Environment ────────────────────────────────────────
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = os.getenv("DEBUG", "true").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # ── Rate Limiting ──────────────────────────────────────
    rate_limit_messages: int = int(os.getenv("RATE_LIMIT_MESSAGES", "30"))
    rate_limit_window: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

    # ── XP System ─────────────────────────────────────────
    xp_per_quiz: int = int(os.getenv("XP_PER_QUIZ", "10"))
    xp_per_lesson: int = int(os.getenv("XP_PER_LESSON", "20"))
    xp_per_streak: int = int(os.getenv("XP_PER_STREAK", "5"))
    xp_perfect_score_bonus: int = int(os.getenv("XP_PERFECT_SCORE_BONUS", "15"))

    # ── Ranks ──────────────────────────────────────────────
    ranks: List[dict] = field(default_factory=lambda: [
        {"name": "🥚 Newbie",            "min_xp": 0,      "emoji": "🥚"},
        {"name": "🛡️ Firewall Defender",  "min_xp": 100,    "emoji": "🛡️"},
        {"name": "⚔️ Cyber Warrior",      "min_xp": 300,    "emoji": "⚔️"},
        {"name": "🥷 Cyber Ninja",        "min_xp": 700,    "emoji": "🥷"},
        {"name": "🔬 SOC Analyst",        "min_xp": 1500,   "emoji": "🔬"},
        {"name": "🎯 Threat Hunter",      "min_xp": 3000,   "emoji": "🎯"},
        {"name": "👑 Elite Analyst",      "min_xp": 5000,   "emoji": "👑"},
        {"name": "🌐 SOC Master",         "min_xp": 10000,  "emoji": "🌐"},
    ])

    def get_rank(self, xp: int) -> dict:
        """XP bo'yicha rank aniqlash"""
        current_rank = self.ranks[0]
        for rank in self.ranks:
            if xp >= rank["min_xp"]:
                current_rank = rank
        return current_rank

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


# Global config instance
config = Config()
