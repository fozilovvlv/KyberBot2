"""
CyberMind Uz — Top-level Entry Point
Bot + FastAPI birgalikda ishga tushirish: python run.py
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def main():
    import uvicorn
    from bot.main import main as bot_main
    from bot.api.app import app
    from bot.config import config

    # FastAPI server config
    api_config = uvicorn.Config(
        app,
        host=config.api_host,
        port=config.api_port,
        log_level="info",
    )
    api_server = uvicorn.Server(api_config)

    # Bot va API ni parallel ishlatish
    await asyncio.gather(
        bot_main(),
        api_server.serve(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 CyberMind Uz to'xtatildi.")
