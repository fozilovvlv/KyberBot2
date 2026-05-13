"""
CyberMind Uz — APK Analyzer Service
Ta'limiy APK xavfsizlik tahlili
"""
import zipfile
import io
import re
from dataclasses import dataclass
from typing import List


# Xavfli ruxsatlar ro'yxati (ta'limiy maqsadda)
DANGEROUS_PERMISSIONS = {
    "READ_SMS": ("📨 SMS o'qish", 90),
    "SEND_SMS": ("📤 SMS yuborish", 85),
    "RECEIVE_SMS": ("📬 SMS qabul qilish", 80),
    "READ_CONTACTS": ("👥 Kontaktlar o'qish", 60),
    "WRITE_CONTACTS": ("✏️ Kontaktlar yozish", 55),
    "READ_CALL_LOG": ("📞 Qo'ng'iroqlar tarixi", 70),
    "RECORD_AUDIO": ("🎙️ Mikrofon", 85),
    "CAMERA": ("📷 Kamera", 70),
    "ACCESS_FINE_LOCATION": ("📍 Aniq joylashuv", 75),
    "ACCESS_COARSE_LOCATION": ("📍 Taxminiy joylashuv", 50),
    "READ_EXTERNAL_STORAGE": ("💾 Saqlash o'qish", 45),
    "WRITE_EXTERNAL_STORAGE": ("💾 Saqlash yozish", 50),
    "GET_ACCOUNTS": ("👤 Akkauntlar", 65),
    "USE_CREDENTIALS": ("🔑 Hisob ma'lumotlari", 80),
    "BIND_ACCESSIBILITY_SERVICE": ("♿ Accessibility — SPYWARE belgisi!", 95),
    "DEVICE_ADMIN": ("👑 Qurilma admin huquqi — XAVFLI!", 98),
    "INSTALL_PACKAGES": ("📦 Ilovalar o'rnatish", 85),
    "RECEIVE_BOOT_COMPLETED": ("🔄 Yuklanishda ishga tushish", 60),
    "READ_PHONE_STATE": ("📱 Telefon holati", 65),
    "CALL_PHONE": ("📞 Qo'ng'iroq qilish", 75),
    "PROCESS_OUTGOING_CALLS": ("📤 Chiquvchi qo'ng'iroqlar", 80),
}

SAFE_PERMISSIONS = {
    "INTERNET", "ACCESS_NETWORK_STATE", "ACCESS_WIFI_STATE",
    "VIBRATE", "WAKE_LOCK", "RECEIVE_BOOT_COMPLETED",
    "FOREGROUND_SERVICE", "REQUEST_INSTALL_PACKAGES",
}


@dataclass
class APKResult:
    file_name: str
    package_name: str
    file_size_mb: float
    dangerous_permissions: List[tuple]  # (permission, description, risk)
    total_permissions: int
    malware_probability: int
    spyware_probability: int
    trojan_probability: int
    security_score: int
    verdict: str
    verdict_emoji: str
    bar: str


class APKService:
    """Ta'limiy APK xavfsizlik tahlil servisi"""

    def analyze(self, file_data: bytes, file_name: str) -> APKResult:
        file_size_mb = len(file_data) / (1024 * 1024)
        package_name = "noma'lum"
        found_dangerous = []
        total_permissions = 0

        # APK — aslida ZIP fayli
        try:
            with zipfile.ZipFile(io.BytesIO(file_data)) as apk:
                # AndroidManifest.xml ni qidirish
                if "AndroidManifest.xml" in apk.namelist():
                    manifest = apk.read("AndroidManifest.xml")
                    manifest_text = manifest.decode("utf-8", errors="ignore")

                    # Package name
                    pkg_match = re.search(
                        r'package="([^"]+)"', manifest_text
                    )
                    if pkg_match:
                        package_name = pkg_match.group(1)

                    # Ruxsatlar
                    permissions_found = re.findall(
                        r'android\.permission\.(\w+)', manifest_text
                    )
                    total_permissions = len(set(permissions_found))

                    for perm in set(permissions_found):
                        if perm in DANGEROUS_PERMISSIONS:
                            desc, risk = DANGEROUS_PERMISSIONS[perm]
                            found_dangerous.append((perm, desc, risk))

        except Exception:
            # ZIP ochib bo'lmasa, simulatsiya
            pass

        # Xavf hisoblash
        if found_dangerous:
            risk_scores = [r for _, _, r in found_dangerous]
            avg_risk = sum(risk_scores) / len(risk_scores)
            max_risk = max(risk_scores)
        else:
            avg_risk = 0
            max_risk = 0

        # Malware ehtimoli
        malware_prob = min(100, int(avg_risk * 0.8))

        # Spyware — accessibility yoki device admin bo'lsa
        spyware_prob = 0
        for perm, _, _ in found_dangerous:
            if perm in ("BIND_ACCESSIBILITY_SERVICE", "DEVICE_ADMIN"):
                spyware_prob = 85
                break
        if not spyware_prob and found_dangerous:
            spyware_prob = min(80, int(avg_risk * 0.6))

        # Trojan — SMS + install packages
        trojan_perms = {"READ_SMS", "SEND_SMS", "INSTALL_PACKAGES"}
        found_perm_names = {p for p, _, _ in found_dangerous}
        if trojan_perms.intersection(found_perm_names):
            trojan_prob = 75
        else:
            trojan_prob = min(60, int(avg_risk * 0.4))

        # Xavfsizlik balli
        security_score = max(0, 100 - len(found_dangerous) * 8 - int(max_risk * 0.3))

        # Verdict
        if security_score >= 80:
            verdict = "🟢 Xavfsiz ko'rinadi"
            verdict_emoji = "🟢"
        elif security_score >= 50:
            verdict = "🟡 Ehtiyot bo'ling — shubhali ruxsatlar bor"
            verdict_emoji = "🟡"
        else:
            verdict = "🔴 XAVFLI — o'rnatmang!"
            verdict_emoji = "🔴"

        bar = self._make_bar(security_score)

        return APKResult(
            file_name=file_name,
            package_name=package_name,
            file_size_mb=round(file_size_mb, 2),
            dangerous_permissions=sorted(found_dangerous, key=lambda x: -x[2])[:5],
            total_permissions=total_permissions,
            malware_probability=malware_prob,
            spyware_probability=spyware_prob,
            trojan_probability=trojan_prob,
            security_score=security_score,
            verdict=verdict,
            verdict_emoji=verdict_emoji,
            bar=bar,
        )

    def _make_bar(self, score: int, length: int = 10) -> str:
        filled = int(score / 100 * length)
        empty = length - filled
        if score >= 70:
            fill_char = "🟩"
        elif score >= 40:
            fill_char = "🟨"
        else:
            fill_char = "🟥"
        return f"{fill_char * filled}{'⬜' * empty} {score}%"
