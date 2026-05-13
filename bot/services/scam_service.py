"""
CyberMind Uz — Scam Detector Service
AI-based scam/phishing text tahlili (rule-based NLP)
"""
import re
from dataclasses import dataclass
from typing import List

# Urgency va qo'rqitish taktikalari
URGENCY_PATTERNS = [
    r"(shoshilinch|urgent|asap|darhol|zudlik|bugun|hoziroq|last chance)",
    r"(срочно|немедленно|сейчас же|последний шанс|сегодня только)",
    r"(limited time|act now|expires today|don't wait|immediately)",
]

FEAR_PATTERNS = [
    r"(hisob.*o'chir|akkaunt.*blok|karta.*blok|suspicious activity)",
    r"(аккаунт.*заблок|карта.*заблок|подозрительная активность|счёт закрыт)",
    r"(account.*suspend|card.*block|unusual activity|security breach)",
]

GREED_PATTERNS = [
    r"(bepul|sovg'a|g'olib|yutdingiz|yutish|prize|winner|free)",
    r"(бесплатно|приз|победитель|выиграли|подарок|вознаграждение)",
    r"(won|winner|free gift|congratulations|selected|reward|bonus)",
]

CREDENTIAL_PATTERNS = [
    r"(parol.*yuboring|login.*yuboring|kod.*yuboring|SMS.*kod)",
    r"(пароль.*отправь|логин.*введите|код.*смс|подтвердите)",
    r"(send.*password|enter.*otp|provide.*credentials|verify.*account)",
]

FAKE_SENDER_PATTERNS = [
    r"(telegram.*support|instagram.*team|google.*security|microsoft.*alert)",
    r"(bank.*notification|paypal.*alert|amazon.*account|apple.*id)",
]

ADVICE_BY_LANG = {
    "uz": [
        "🔒 Hech qachon parol yoki OTP kodini ulashmang",
        "🔗 Havolalarni bosishdan avval tekshiring",
        "📞 Shubhali bo'lsa, rasmiy raqam orqali qo'ng'iroq qiling",
        "🏦 Banklar hech qachon SMS orqali ma'lumot so'ramaydi",
    ],
    "ru": [
        "🔒 Никогда не делитесь паролями или OTP кодами",
        "🔗 Проверяйте ссылки перед нажатием",
        "📞 При сомнении звоните по официальному номеру",
        "🏦 Банки никогда не запрашивают данные по SMS",
    ],
    "en": [
        "🔒 Never share your password or OTP codes",
        "🔗 Check links before clicking",
        "📞 If in doubt, call the official number",
        "🏦 Banks never ask for credentials via SMS",
    ],
}


@dataclass
class ScamResult:
    text: str
    probability: int       # 0–100
    verdict: str
    verdict_icon: str
    tactics_found: List[str]
    advice: List[str]


class ScamService:
    """AI Scam Detector — Rule-based NLP tahlil"""

    def analyze(self, text: str, lang: str = "uz") -> ScamResult:
        text_lower = text.lower()
        score = 0
        tactics = []

        # 1. Urgency (shoshilinch) tekshirish
        for pattern in URGENCY_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 20
                tactics.append("⚡ Shoshilinch bosim (urgency)")
                break

        # 2. Qo'rqitish taktikasi
        for pattern in FEAR_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 25
                tactics.append("😱 Qo'rqitish taktikasi (fear)")
                break

        # 3. Ochko'zlik taktikasi (greed)
        for pattern in GREED_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 20
                tactics.append("💰 Ochko'zlik taktikasi (too good to be true)")
                break

        # 4. Credential so'rash
        for pattern in CREDENTIAL_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 35
                tactics.append("🔑 Maxfiy ma'lumot so'ralmoqda!")
                break

        # 5. Soxta jo'natuvchi
        for pattern in FAKE_SENDER_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 25
                tactics.append("🎭 Soxta jo'natuvchi nomi")
                break

        # 6. Havolalar soni
        url_count = len(re.findall(r'https?://\S+', text))
        if url_count > 2:
            score += 15
            tactics.append(f"🔗 Ko'p havolalar ({url_count} ta)")

        # 7. Katta harflar (ALL CAPS)
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        if caps_ratio > 0.4:
            score += 10
            tactics.append("📢 Ko'p katta harflar — bosim belgisi")

        # Score chegaralash
        score = min(score, 100)

        # Verdict aniqlash
        if score >= 70:
            verdict = "🔴 SCAM / Firibgarlik"
            verdict_icon = "🔴"
        elif score >= 40:
            verdict = "🟡 Shubhali"
            verdict_icon = "🟡"
        else:
            verdict = "🟢 Xavfsiz ko'rinadi"
            verdict_icon = "🟢"

        advice = ADVICE_BY_LANG.get(lang, ADVICE_BY_LANG["uz"])

        if not tactics:
            tactics = ["✅ Aniq scam belgilari topilmadi"]

        return ScamResult(
            text=text[:100],
            probability=score,
            verdict=verdict,
            verdict_icon=verdict_icon,
            tactics_found=tactics,
            advice=advice[:2],
        )
