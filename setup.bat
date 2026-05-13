@echo off
echo ========================================
echo    CyberMind Uz - Windows Setup
echo ========================================
echo.

echo [1/4] Python versiyasini tekshirish...
python --version
if %errorlevel% neq 0 (
    echo XATO: Python o'rnatilmagan!
    echo https://python.org dan yuklab oling
    pause
    exit /b 1
)

echo.
echo [2/4] Virtual muhit yaratish...
if not exist "venv" (
    python -m venv venv
    echo Virtual muhit yaratildi.
) else (
    echo Virtual muhit allaqachon mavjud.
)

echo.
echo [3/4] Kutubxonalarni o'rnatish...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet

echo.
echo [4/4] Database yaratish...
python -c "import asyncio; from database.base import init_db; asyncio.run(init_db())"

echo.
echo ========================================
echo    O'rnatish tugallandi!
echo ========================================
echo.
echo Botni ishga tushirish uchun:
echo   venv\Scripts\activate
echo   python run.py
echo.
pause
