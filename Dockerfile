FROM python:3.12-slim

# Tizim kutubxonalari (QR uchun libzbar)
RUN apt-get update && apt-get install -y \
    libzbar0 \
    libzbar-dev \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kod nusxasi
COPY . .

# Cloud Run uchun PORT environment variable
ENV PORT=8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${PORT}/health')" || exit 1

# Bot + FastAPI birgalikda ishga tushirish
CMD ["python", "run.py"]
