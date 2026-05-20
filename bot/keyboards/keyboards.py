"""
CyberMind Uz — Main Keyboards
Reply va Inline klaviaturalar
"""
from __future__ import annotations
from typing import List, Dict
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from bot.middlewares.i18n_middleware import t


def get_main_menu(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Asosiy menyu — Reply Keyboard"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "btn_password")),
                KeyboardButton(text=t(lang, "btn_qr")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_link")),
                KeyboardButton(text=t(lang, "btn_apk")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_scam")),
                KeyboardButton(text=t(lang, "btn_quiz")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_lessons")),
                KeyboardButton(text=t(lang, "btn_arena")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_leaderboard")),
                KeyboardButton(text=t(lang, "btn_achievements")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_emergency")),
                KeyboardButton(text=t(lang, "btn_settings")),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Menyu...",
    )


def get_back_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Faqat 'Ortga' tugmasi"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_home"))],
        ],
        resize_keyboard=True,
    )


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Til tanlash inline keyboard"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def get_cancel_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Bekor qilish tugmasi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_home"), callback_data="go:home")]
        ]
    )


def get_confirm_keyboard(lang: str = "uz",
                         confirm_data: str = "confirm",
                         cancel_data: str = "cancel") -> InlineKeyboardMarkup:
    """Tasdiqlash / Bekor qilish"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_yes"), callback_data=confirm_data),
                InlineKeyboardButton(text=t(lang, "btn_no"), callback_data=cancel_data),
            ]
        ]
    )


def get_quiz_topic_keyboard(topics: List[Dict], lang: str = "uz") -> InlineKeyboardMarkup:
    """Quiz mavzu tanlash"""
    buttons = []
    for topic in topics:
        buttons.append([
            InlineKeyboardButton(
                text=f"{topic['emoji']} {topic['name']}",
                callback_data=f"quiz_topic:{topic['id']}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="go:home")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_quiz_difficulty_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Quiz qiyinlik darajasi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_easy"), callback_data="diff:easy"),
                InlineKeyboardButton(text=t(lang, "btn_medium"), callback_data="diff:medium"),
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_hard"), callback_data="diff:hard"),
                InlineKeyboardButton(text=t(lang, "btn_adaptive"), callback_data="diff:adaptive"),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="go:home")],
        ]
    )


def get_quiz_answer_keyboard(options: List[str],
                              question_id: int) -> InlineKeyboardMarkup:
    """Quiz javob variantlari — A, B, C, D"""
    labels = ["🅐", "🅑", "🅒", "🅓"]
    buttons = []
    for i, option in enumerate(options):
        label = labels[i] if i < len(labels) else str(i + 1)
        buttons.append([
            InlineKeyboardButton(
                text=f"{label} {option}",
                callback_data=f"quiz_ans:{question_id}:{i}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_emergency_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Favqulodda vaziyat tugmalari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "emergency_telegram_btn"), callback_data="emergency:telegram")],
            [InlineKeyboardButton(text=t(lang, "emergency_password_btn"), callback_data="emergency:password")],
            [InlineKeyboardButton(text=t(lang, "emergency_2fa_btn"), callback_data="emergency:2fa")],
            [InlineKeyboardButton(text=t(lang, "emergency_hacked_btn"), callback_data="emergency:hacked")],
            [InlineKeyboardButton(text=t(lang, "emergency_bank_btn"), callback_data="emergency:bank")],
            [InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="go:home")],
        ]
    )


def get_lesson_keyboard(lesson_id: int, lang: str = "uz",
                        completed: bool = False) -> InlineKeyboardMarkup:
    """Dars tugmalari"""
    buttons = []
    if not completed:
        buttons.append([
            InlineKeyboardButton(
                text=t(lang, "lesson_done_btn"),
                callback_data=f"lesson_done:{lesson_id}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="go:lessons")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_phishing_keyboard(scenario_id: int, lang: str = "uz") -> InlineKeyboardMarkup:
    """Phishing stsenariy javob tugmalari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "phishing_btn_scam"),
                    callback_data=f"phish:{scenario_id}:scam"
                ),
                InlineKeyboardButton(
                    text=t(lang, "phishing_btn_legit"),
                    callback_data=f"phish:{scenario_id}:legit"
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_home"), callback_data="go:home")],
        ]
    )


def get_settings_keyboard(lang: str = "uz",
                           notifications: bool = True) -> InlineKeyboardMarkup:
    """Sozlamalar tugmalari"""
    notif_text = f"{t(lang, 'settings_notifications_label')}: ✅" if notifications else f"{t(lang, 'settings_notifications_label')}: ❌"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "settings_change_lang"), callback_data="settings:language")],
            [InlineKeyboardButton(text=notif_text, callback_data="settings:notifications")],
            [InlineKeyboardButton(text=t(lang, "settings_quiz_difficulty"), callback_data="settings:difficulty")],
            [InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="go:home")],
        ]
    )


def get_admin_keyboard() -> InlineKeyboardMarkup:
    """Admin panel tugmalari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="admin:broadcast")],
            [InlineKeyboardButton(text="📊 Statistika", callback_data="admin:stats")],
            [InlineKeyboardButton(text="❓ Savollar boshqarish", callback_data="admin:questions")],
            [InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users")],
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="go:home")],
        ]
    )
