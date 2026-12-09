.PHONY: help install install-dev run run-worker test test-cov lint format clean docker-up docker-down docker-logs

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install production dependencies
	pip install -r requirements.txt

install-dev:  ## Install development dependencies
	pip install -r requirements-dev.txt

run:  ## Start the web server
	REDIS_URL=redis://localhost:6379/0 python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

run-worker:  ## Start the RQ worker
	REDIS_URL=redis://localhost:6379/0 python -m app.worker

test:  ## Run tests
	pytest tests/ -v

test-cov:  ## Run tests with coverage report
	pytest tests/ -v --cov=app --cov-report=term-missing

lint:  ## Run linters (if configured)
	ruff check app/ || true
	mypy app/ || true

format:  ## Format code (if configured)
	ruff format app/ || true

clean:  ## Remove temporary files and cached data
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf .coverage htmlcov
	rm -rf /tmp/docforge

docker-up:  ## Build and start all services with Docker Compose
	docker compose up --build

docker-up-d:  ## Build and start all services in detached mode
	docker compose up --build -d

docker-down:  ## Stop and remove all services
	docker compose down

docker-logs:  ## Tail logs from all services
	docker compose logs -f
