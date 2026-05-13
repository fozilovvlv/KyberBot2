# ============================================================
# CyberMind Uz — Makefile
# Qulay buyruqlar
# ============================================================

.PHONY: help install run run-docker stop logs clean db-init

help: ## Buyruqlar ro'yxati
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Python kutubxonalarni o'rnatish
	pip install -r requirements.txt

run: ## Botni local ishga tushirish
	python -m bot.main

run-api: ## FastAPI serverni ishga tushirish
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

run-docker: ## Docker bilan ishga tushirish
	docker-compose up --build -d

stop: ## Docker to'xtatish
	docker-compose down

logs: ## Bot loglarini ko'rish
	docker-compose logs -f bot

logs-api: ## API loglarini ko'rish
	docker-compose logs -f api

db-init: ## DB jadvallarini yaratish
	python -c "import asyncio; from database.base import init_db; asyncio.run(init_db())"

clean: ## Cache va temp fayllarni o'chirish
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -name "*.db" -delete

format: ## Kodni formatlash
	black . && isort .

test: ## Testlarni ishga tushirish
	pytest tests/ -v

webapp-install: ## Mini App kutubxonalarni o'rnatish
	cd webapp && npm install

webapp-dev: ## Mini App dev server
	cd webapp && npm run dev

webapp-build: ## Mini App build
	cd webapp && npm run build

setup: install db-init ## To'liq sozlash (birinchi ishga tushirish)
	@echo "✅ CyberMind Uz tayyor!"
	@echo "🚀 Botni ishga tushirish: make run"
