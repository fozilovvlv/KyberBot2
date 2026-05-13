"""
CyberMind Uz — FSM States
Barcha state guruhlari
"""
from aiogram.fsm.state import State, StatesGroup


class LanguageSetup(StatesGroup):
    """Til tanlash"""
    choosing_language = State()


class PasswordAnalyzer(StatesGroup):
    """Parol tekshirish rejimi — LOOPDA ishlaydi"""
    waiting_for_password = State()


class QRAnalyzer(StatesGroup):
    """QR tekshirish rejimi — LOOPDA ishlaydi"""
    waiting_for_qr = State()


class LinkAnalyzer(StatesGroup):
    """Link tekshirish rejimi — LOOPDA ishlaydi"""
    waiting_for_link = State()


class APKAnalyzer(StatesGroup):
    """APK tekshirish rejimi — LOOPDA ishlaydi"""
    waiting_for_apk = State()


class ScamDetector(StatesGroup):
    """Scam aniqlash rejimi — LOOPDA ishlaydi"""
    waiting_for_text = State()


class QuizSession(StatesGroup):
    """Quiz sessiya"""
    choosing_topic = State()
    choosing_difficulty = State()
    answering = State()
    viewing_result = State()


class LessonSession(StatesGroup):
    """Dars ko'rish"""
    choosing_topic = State()
    reading_lesson = State()


class PhishingSimulator(StatesGroup):
    """Phishing simulatsiya"""
    viewing_scenario = State()
    waiting_response = State()


class CyberEmergency(StatesGroup):
    """Favqulodda vaziyat"""
    choosing_emergency_type = State()
    viewing_guide = State()


class SettingsMenu(StatesGroup):
    """Sozlamalar"""
    main = State()
    choosing_language = State()
    choosing_difficulty = State()


class AdminPanel(StatesGroup):
    """Admin panel"""
    main = State()
    broadcast_input = State()
    broadcast_confirm = State()
    add_question_topic = State()
    add_question_text = State()
    add_question_options = State()
    add_question_answer = State()
    manage_user = State()
