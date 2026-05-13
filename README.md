# 🛡️ CyberMind Uz — Telegram CyberSecurity Education Platform

> **Production-level EdTech + CyberSecurity startup** | 2026

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-blue)](https://aiogram.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org)

---

## 🚀 Loyiha haqida

**CyberMind Uz** — O'zbek tili, Rus tili va Ingliz tilida ishlaydi.
- 🤖 **Telegram Bot** — aiogram 3.x, FSM, ko'p tilli
- 📱 **Telegram Mini App** — Next.js, TailwindCSS, Framer Motion
- 👑 **Admin Panel** — FastAPI + broadcast + statistika

---

## ✨ Asosiy funksiyalar

| Funksiya | Tavsif |
|----------|---------|
| 🔐 Parol tekshirish | Entropy, crack time, visual bar |
| 📷 QR Analyzer | QR o'qish + URL tahlil |
| 🔗 Link Analyzer | Phishing, homograph, trust score |
| 📱 APK Analyzer | Ta'limiy permission tahlil |
| 🧠 AI Scam Detector | NLP asosida scam aniqlash |
| 📝 Quiz tizimi | 10+ mavzu, adaptiv qiyinlik |
| 📚 Darslar | Ko'p tilli dars kontent |
| 🎭 Phishing Simulator | Haqiqiy stsenariylar |
| ⚠️ Cyber Emergency | Qadamli himoya ko'rsatmalar |
| 🏆 Leaderboard | TOP-10 reyting |
| 🎖️ Achievements | 12+ yutuq tizimi |
| ⚡ XP + Darajalar | 8 ta rank, streak tizimi |
| 🌐 3 ta til | O'zbek, Rus, Ingliz |

---

## 📁 Loyiha strukturasi

```
KyberBot2/
├── bot/                    # Telegram Bot
│   ├── handlers/           # 13 ta handler
│   ├── services/           # Biznes mantiq
│   ├── middlewares/        # Auth, i18n, rate-limit
│   ├── keyboards/          # Reply + Inline keyboards
│   ├── states/             # FSM states
│   ├── locales/            # uz/ru/en tarjimalar
│   ├── config.py           # Sozlamalar
│   └── main.py             # Bot entry point
├── database/               # Database qatlami
│   ├── models/             # SQLAlchemy models
│   ├── repositories/       # Repository pattern
│   └── base.py             # Engine + session
├── api/                    # FastAPI backend
├── webapp/                 # Next.js Mini App
├── docker-compose.yml      # Docker
├── Dockerfile
├── requirements.txt
├── run.py                  # Ishga tushirish
└── setup.bat               # Windows setup
```

---

## ⚡ Tezkor boshlash (Windows)

### 1️⃣ Avtomatik o'rnatish
```bat
setup.bat
```

### 2️⃣ Qo'lda o'rnatish
```bash
# Virtual muhit
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Linux/Mac

# Kutubxonalar
pip install -r requirements.txt

# Database yaratish
python -c "import asyncio; from database.base import init_db; asyncio.run(init_db())"

# Botni ishga tushirish
python run.py
```

### 3️⃣ Docker bilan (Production)
```bash
docker-compose up --build -d
```

---

## 🆓 Bepul Hosting Rejasi

| Xizmat | Platforma | Bepul limit |
|--------|-----------|-------------|
| 🤖 Bot | Railway.app | 500 soat/oy |
| 🗄️ DB | Supabase | 500MB bepul |
| ⚡ Redis | Upstash | 10K req/kun |
| 📱 Mini App | Vercel | Cheksiz bepul |

### Railway.app ga deploy qilish:
1. [railway.app](https://railway.app) ga kiring
2. "New Project" → "Deploy from GitHub"
3. `.env` o'zgaruvchilarini qo'shing
4. `python run.py` ni start command sifatida kiriting

### Vercel ga Mini App deploy:
```bash
cd webapp
npm install
npm run build
# Vercel CLI:
npx vercel --prod
```

---

## ⚙️ Sozlash (.env)

```env
BOT_TOKEN=your_bot_token
ADMIN_IDS=your_telegram_id
DATABASE_URL=sqlite+aiosqlite:///./cybermind.db  # Local
# yoki PostgreSQL (Supabase):
# DATABASE_URL=postgresql+asyncpg://user:pass@host/db
WEBAPP_URL=https://your-app.vercel.app
```

---

## 🤖 Bot Buyruqlari

| Buyruq | Tavsif |
|--------|---------|
| `/start` | Botni boshlash |
| `/admin` | Admin paneli (faqat adminlar) |

---

## 🎮 Gamification tizimi

```
🥚 Newbie       → 0 XP
🛡️ Firewall     → 100 XP  
⚔️ Cyber Warrior → 300 XP
🥷 Cyber Ninja  → 700 XP
🔬 SOC Analyst  → 1500 XP
🎯 Threat Hunter → 3000 XP
👑 Elite Analyst → 5000 XP
🌐 SOC Master   → 10000 XP
```

---

## 📞 Aloqa

- Telegram: @CyberMindUzBot
- Admin: @your_username

---

## 📄 Litsenziya

MIT License — CyberMind Uz Team 2026
