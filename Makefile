.PHONY: help install run-backend run-frontend test lint format

help:
	@echo "NutriSync AI Management Commands:"
	@echo "  install       Install both backend and frontend dependencies"
	@echo "  run-backend   Start the FastAPI backend server"
	@echo "  run-frontend  Start the Expo frontend"
	@echo "  test          Run backend tests"
	@echo "  lint          Run linting checks (ruff)"
	@echo "  format        Format code (ruff)"

install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

run-backend:
	cd backend && uvicorn main:app --reload --port 8000

run-frontend:
	cd frontend && npx expo start

test:
	cd backend && pytest

lint:
	cd backend && ruff check .

format:
	cd backend && ruff format .
