"""
CyberMind Uz — Password Service
Parol xavfsizligini tahlil qilish
"""
import re
import math
import hashlib
from dataclasses import dataclass
from typing import List


# Ko'p ishlatiladigan zaif parollar
COMMON_PASSWORDS = {
    "123456", "password", "123456789", "12345678", "12345",
    "1234567", "1234567890", "qwerty", "abc123", "111111",
    "123123", "admin", "letmein", "welcome", "monkey",
    "dragon", "master", "password1", "iloveyou", "sunshine",
    "princess", "football", "qwerty123", "admin123", "pass123",
    "test", "hello", "login", "superman", "batman",
    "123qwe", "qazwsx", "zxcvbn", "asdfgh", "123321",
}

# Ketma-ket belgilar
SEQUENCES = [
    "abcdefghijklmnopqrstuvwxyz",
    "qwertyuiopasdfghjklzxcvbnm",
    "0123456789",
    "!@#$%^&*()",
]


@dataclass
class PasswordResult:
    password: str
    score: int           # 0–100
    entropy: float
    crack_time: str
    verdict: str
    verdict_emoji: str
    details: List[str]
    recommendations: List[str]
    bar: str


class PasswordService:
    """Parol xavfsizligi tahlil servisi"""

    def analyze(self, password: str) -> PasswordResult:
        score = 0
        details = []
        recommendations = []

        # 1. Uzunlik tekshirish
        length = len(password)
        if length < 6:
            details.append("❌ Juda qisqa (6 dan kam)")
            recommendations.append("➕ Kamida 12 ta belgi ishlating")
        elif length < 8:
            score += 10
            details.append("⚠️ Qisqa uzunlik (8 dan kam)")
            recommendations.append("➕ Kamida 12 ta belgi ishlating")
        elif length < 12:
            score += 25
            details.append("🟡 O'rta uzunlik")
            recommendations.append("➕ 16+ belgi yanada xavfsizroq")
        elif length < 16:
            score += 35
            details.append("✅ Yaxshi uzunlik")
        else:
            score += 40
            details.append("✅ Ajoyib uzunlik!")

        # 2. Harflar tekshirish
        has_upper = bool(re.search(r'[A-Z]', password))
        has_lower = bool(re.search(r'[a-z]', password))
        has_digit = bool(re.search(r'\d', password))
        has_special = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password))

        if has_upper:
            score += 10
            details.append("✅ Katta harflar mavjud")
        else:
            recommendations.append("➕ Katta harflar qo'shing (A-Z)")

        if has_lower:
            score += 5
            details.append("✅ Kichik harflar mavjud")
        else:
            recommendations.append("➕ Kichik harflar qo'shing (a-z)")

        if has_digit:
            score += 10
            details.append("✅ Raqamlar mavjud")
        else:
            recommendations.append("➕ Raqamlar qo'shing (0-9)")

        if has_special:
            score += 20
            details.append("✅ Maxsus belgilar mavjud")
        else:
            recommendations.append("➕ Maxsus belgilar qo'shing (!@#$%)")

        # 3. Ko'p ishlatiladigan parollar
        if password.lower() in COMMON_PASSWORDS:
            score = max(0, score - 50)
            details.append("🔴 Bu parol juda mashhur va xavfli!")
            recommendations.append("🔄 Butunlay boshqacha parol tanlang")

        # 4. Takroriy belgilar
        if re.search(r'(.)\1{2,}', password):
            score = max(0, score - 10)
            details.append("⚠️ Takroriy belgilar topildi (aaa, 111)")
            recommendations.append("➡️ Takroriy belgilardan qoching")

        # 5. Ketma-ketlik tekshirish
        pw_lower = password.lower()
        for seq in SEQUENCES:
            for i in range(len(seq) - 2):
                chunk = seq[i:i+3]
                if chunk in pw_lower:
                    score = max(0, score - 10)
                    details.append(f"⚠️ Ketma-ket belgilar: '{chunk}'")
                    recommendations.append("➡️ Ketma-ket belgilardan qoching (abc, 123)")
                    break

        # 6. Entropy hisoblash
        charset = 0
        if has_lower: charset += 26
        if has_upper: charset += 26
        if has_digit: charset += 10
        if has_special: charset += 32
        charset = max(charset, 1)
        entropy = length * math.log2(charset)

        # 7. Buzish vaqti hisoblash
        crack_time = self._estimate_crack_time(entropy)

        # 8. Score chegaralash
        score = max(0, min(100, score))

        # 9. Verdict
        if score >= 80:
            verdict = "💚 Juda kuchli parol!"
            verdict_emoji = "🟢"
        elif score >= 60:
            verdict = "🟡 Yaxshi parol"
            verdict_emoji = "🟡"
        elif score >= 40:
            verdict = "🟠 O'rta parol — kuchaytiring"
            verdict_emoji = "🟠"
        elif score >= 20:
            verdict = "🔴 Zaif parol!"
            verdict_emoji = "🔴"
        else:
            verdict = "💀 Juda xavfli parol!"
            verdict_emoji = "🔴"

        # 10. Progress bar
        bar = self._make_bar(score)

        if not recommendations:
            recommendations.append("🏆 Parolingiz juda yaxshi!")

        return PasswordResult(
            password=password,
            score=score,
            entropy=round(entropy, 1),
            crack_time=crack_time,
            verdict=verdict,
            verdict_emoji=verdict_emoji,
            details=details,
            recommendations=recommendations,
            bar=bar,
        )

    def _estimate_crack_time(self, entropy: float) -> str:
        """Entropy bo'yicha buzish vaqtini hisoblash"""
        # 1 milliard taxmin/sekund (zamonaviy GPU)
        guesses_per_second = 1_000_000_000
        combinations = 2 ** entropy
        seconds = combinations / guesses_per_second

        if seconds < 1:
            return "< 1 soniya ⚡"
        elif seconds < 60:
            return f"≈ {int(seconds)} soniya ⏱️"
        elif seconds < 3600:
            return f"≈ {int(seconds/60)} daqiqa ⏱️"
        elif seconds < 86400:
            return f"≈ {int(seconds/3600)} soat 🕐"
        elif seconds < 31536000:
            return f"≈ {int(seconds/86400)} kun 📅"
        elif seconds < 31536000 * 100:
            return f"≈ {int(seconds/31536000)} yil 🛡️"
        elif seconds < 31536000 * 1000000:
            return f"≈ {int(seconds/31536000):,} yil 🏆"
        else:
            return "≈ Millionlab yil 👑"

    def _make_bar(self, score: int, length: int = 10) -> str:
        """Visual progress bar"""
        filled = int(score / 100 * length)
        empty = length - filled

        if score >= 80:
            fill_char = "🟩"
        elif score >= 60:
            fill_char = "🟨"
        elif score >= 40:
            fill_char = "🟧"
        else:
            fill_char = "🟥"

        bar = fill_char * filled + "⬜" * empty
        return f"{bar} {score}%"
