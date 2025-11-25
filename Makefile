.PHONY: help setup dev-up dev-down migrate migrate-create test lint format clean

help:
	@echo "Klean - AI Dashboard Analyzer"
	@echo ""
	@echo "Available commands:"
	@echo "  make setup          - Initial project setup"
	@echo "  make dev-up         - Start development infrastructure (DB, Redis, MinIO)"
	@echo "  make dev-down       - Stop development infrastructure"
	@echo "  make migrate        - Run database migrations"
	@echo "  make migrate-create - Create new migration (use MSG='description')"
	@echo "  make run            - Run backend server"
	@echo "  make test           - Run tests"
	@echo "  make lint           - Run linting"
	@echo "  make format         - Format code"
	@echo "  make clean          - Clean temporary files"

setup:
	@echo "Setting up project..."
	cd backend && cp .env.example .env || true
	@echo "Please edit backend/.env with your API keys"
	@echo "Then run: make dev-up && make migrate && make run"

dev-up:
	@echo "Starting development infrastructure..."
	docker-compose up -d postgres redis minio minio-init
	@echo "Waiting for services to be ready..."
	sleep 5
	@echo "Infrastructure ready!"

dev-down:
	@echo "Stopping development infrastructure..."
	docker-compose down

migrate:
	@echo "Running database migrations..."
	cd backend && alembic upgrade head

migrate-create:
	@echo "Creating new migration..."
	cd backend && alembic revision --autogenerate -m "$(MSG)"

run:
	@echo "Starting backend server..."
	cd backend && uvicorn app.main:app --reload --port 8000

test:
	@echo "Running tests..."
	cd backend && pytest -v

test-cov:
	@echo "Running tests with coverage..."
	cd backend && pytest --cov=app --cov-report=html tests/

lint:
	@echo "Running linter..."
	cd backend && ruff check .

format:
	@echo "Formatting code..."
	cd backend && ruff format .

clean:
	@echo "Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "Clean complete!"

# Quick start for new developers
quickstart: setup dev-up
	@echo ""
	@echo "Infrastructure started! Next steps:"
	@echo "1. Edit backend/.env with your API keys"
	@echo "2. Run: make migrate"
	@echo "3. Run: make run"
	@echo "4. Open http://localhost:8000/docs"
