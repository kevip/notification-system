.PHONY: help db migrate seed dev up down

.DEFAULT_GOAL := help

help: ## List available commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

db: ## Start Postgres and wait until it accepts connections
	docker compose up -d --wait db

migrate: db ## Run migrations
	uv run alembic upgrade head

seed: ## Run seeds
	docker compose exec api uv run python scripts/seed.py

dev: migrate ## Run the API in dev modee
	docker compose stop api
	uv run fastapi dev

.env:
	@echo "Missing .env. You need to copy it from .env.example and set env variables"; exit 1

up: .env ## Build and start api + database
	docker compose up -d --build --wait
	@echo "Ready at PORT 8000"

down: ## Stop container
	docker compose down

test: ## Run unit tests
	uv run pytest -v

lint: ## Check lint
	uv run ruff check .

lintfix: ## Fix lint
	uv run ruff check --fix .

format: ## Check format
	uv run ruff format --check .

formatfix: ## Fix format
	uv run ruff format .
