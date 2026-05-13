"""
CyberMind Uz — FastAPI Application
Bot bilan parallel ishlaydigan REST API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from bot.api.auth_router import router as auth_router
from bot.api.games_router import router as games_router

app = FastAPI(
    title="CyberMind Uz API",
    version="2.0.0",
    description="CyberMind Uz Mini App REST API — Kiberxavfsizlik Platforma",
)

# CORS — Vercel va local Next.js uchun
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Production da: ["https://your-app.vercel.app"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router)
app.include_router(games_router)


@app.get("/")
async def root():
    return {
        "status": "ok",
        "service": "CyberMind Uz API",
        "version": "2.0.0",
        "endpoints": ["/api/auth", "/api/games"],
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "CyberMind Uz"}
