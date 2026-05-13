"""
CyberMind Uz — Link Analyzer Service
URL xavfsizligini tekshirish
"""
import re
from urllib.parse import urlparse
from dataclasses import dataclass
from typing import List


# Phishing kalit so'zlar
PHISHING_KEYWORDS = [
    "secure-login", "account-verify", "update-account", "confirm-identity",
    "bank-secure", "paypal-secure", "amazon-verify", "google-verify",
    "telegram-login", "instagram-secure", "facebook-confirm",
    "free-iphone", "win-prize", "claim-now", "limited-offer",
    "urgent-action", "immediate-action", "verify-now", "suspended",
    "credential", "signin-verify",
]

# Xavfli domenlar (misol uchun)
SUSPICIOUS_TLDS = [".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".click"]

# Qisqartiruvchi xizmatlar
URL_SHORTENERS = [
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly",
    "short.link", "rebrand.ly", "cutt.ly", "shorturl.at",
]

# Ishonchli domenlar
TRUSTED_DOMAINS = [
    "google.com", "gmail.com", "youtube.com", "facebook.com",
    "instagram.com", "twitter.com", "telegram.org", "t.me",
    "microsoft.com", "apple.com", "amazon.com", "paypal.com",
    "wikipedia.org", "github.com", "linkedin.com",
]


@dataclass
class LinkResult:
    url: str
    domain: str
    trust_score: int      # 0–100
    status: str           # safe / suspicious / dangerous
    safety_icon: str
    has_https: bool
    is_shortener: bool
    issues: List[str]
    details: List[str]


class LinkService:
    """Link xavfsizlik tahlil servisi"""

    def analyze(self, url: str) -> LinkResult:
        # URL normalizatsiya
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower().replace("www.", "")
        except Exception:
            return self._error_result(url)

        trust_score = 100
        issues = []
        details = []

        # 1. HTTPS tekshirish
        has_https = url.startswith("https://")
        if has_https:
            details.append("✅ HTTPS xavfsiz ulanish")
        else:
            trust_score -= 20
            issues.append("⚠️ HTTP — shifrsiz ulanish")

        # 2. Ishonchli domenlar
        is_trusted = any(domain == td or domain.endswith("." + td)
                         for td in TRUSTED_DOMAINS)
        if is_trusted:
            trust_score += 10
            details.append("✅ Ishonchli domen")

        # 3. URL qisqartiruvchi
        is_shortener = any(s in domain for s in URL_SHORTENERS)
        if is_shortener:
            trust_score -= 15
            issues.append("⚠️ URL qisqartiruvchi xizmat — haqiqiy manzil yashirin")

        # 4. Xavfli TLD
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                trust_score -= 25
                issues.append(f"🔴 Shubhali domen uzatmasi: {tld}")
                break

        # 5. Phishing kalit so'zlar
        url_lower = url.lower()
        found_keywords = [kw for kw in PHISHING_KEYWORDS if kw in url_lower]
        if found_keywords:
            trust_score -= len(found_keywords) * 15
            issues.append(f"🔴 Phishing belgilari: {', '.join(found_keywords[:3])}")

        # 6. Homograph hujum — unicode harflar
        try:
            domain.encode("ascii")
        except UnicodeEncodeError:
            trust_score -= 40
            issues.append("🔴 XAVFLI: Unicode/homograph hujum belgilari!")

        # 7. Juda uzun URL
        if len(url) > 200:
            trust_score -= 10
            issues.append("⚠️ Juda uzun URL — shubhali")

        # 8. Ko'p subdomen
        subdomain_count = len(domain.split(".")) - 2
        if subdomain_count > 2:
            trust_score -= 15
            issues.append(f"⚠️ Ko'p subdomenlar ({subdomain_count}) — shubhali")

        # 9. IP manzil
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', domain):
            trust_score -= 30
            issues.append("🔴 IP manzil — xavfli!")

        # Score chegaralash
        trust_score = max(0, min(100, trust_score))

        # Status aniqlash
        if trust_score >= 70:
            status = "Xavfsiz"
            safety_icon = "🟢"
        elif trust_score >= 40:
            status = "Shubhali"
            safety_icon = "🟡"
        else:
            status = "XAVFLI"
            safety_icon = "🔴"

        return LinkResult(
            url=url,
            domain=domain,
            trust_score=trust_score,
            status=status,
            safety_icon=safety_icon,
            has_https=has_https,
            is_shortener=is_shortener,
            issues=issues,
            details=details,
        )

    def _error_result(self, url: str) -> LinkResult:
        return LinkResult(
            url=url, domain="noma'lum", trust_score=0,
            status="XATO", safety_icon="❌",
            has_https=False, is_shortener=False,
            issues=["❌ URL tahlil qilib bo'lmadi"],
            details=[],
        )
