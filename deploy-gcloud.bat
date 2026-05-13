@echo off
REM ============================================================
REM CyberMind Uz — Google Cloud Run Deploy Script
REM Tekin (Free Tier) deploy qilish
REM ============================================================

echo.
echo  ========================================
echo   CyberMind Uz - Google Cloud Deploy
echo  ========================================
echo.

REM ── 1. Loyiha ID ni o'rnating ──────────────────────────
set /p PROJECT_ID="Google Cloud Project ID kiriting: "
set REGION=us-central1
set SERVICE_NAME=cybermind-bot

echo.
echo [1/6] Google Cloud loyihani sozlash...
call gcloud config set project %PROJECT_ID%

echo.
echo [2/6] Kerakli API larni yoqish...
call gcloud services enable cloudbuild.googleapis.com
call gcloud services enable run.googleapis.com
call gcloud services enable artifactregistry.googleapis.com

echo.
echo [3/6] Artifact Registry repo yaratish...
call gcloud artifacts repositories create cybermind-repo ^
    --repository-format=docker ^
    --location=%REGION% ^
    --description="CyberMind Uz Docker images" 2>nul

echo.
echo [4/6] Docker image build qilish va yuklash...
call gcloud builds submit --tag %REGION%-docker.pkg.dev/%PROJECT_ID%/cybermind-repo/%SERVICE_NAME%

echo.
echo [5/6] Cloud Run ga deploy qilish (FREE TIER)...
call gcloud run deploy %SERVICE_NAME% ^
    --image %REGION%-docker.pkg.dev/%PROJECT_ID%/cybermind-repo/%SERVICE_NAME% ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --port 8080 ^
    --memory 512Mi ^
    --cpu 1 ^
    --min-instances 0 ^
    --max-instances 1 ^
    --timeout 300 ^
    --set-env-vars "ENVIRONMENT=production,DEBUG=false"

echo.
echo [6/6] Environment variable larni sozlash...
echo.
echo MUHIM! Quyidagi buyruqni ishga tushirib, maxfiy kalitlarni qo'shing:
echo.
echo gcloud run services update %SERVICE_NAME% --region %REGION% ^
echo   --set-env-vars "BOT_TOKEN=YOUR_BOT_TOKEN,ADMIN_IDS=YOUR_ADMIN_ID,API_SECRET_KEY=YOUR_SECRET,JWT_SECRET=YOUR_JWT_SECRET,DATABASE_URL=sqlite+aiosqlite:///./cybermind.db"
echo.

REM URL ni olish
echo.
echo ========================================
echo   Deploy tugadi! URL ni tekshiring:
echo ========================================
call gcloud run services describe %SERVICE_NAME% --region %REGION% --format="value(status.url)"
echo.

pause
