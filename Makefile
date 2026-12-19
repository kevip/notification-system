.PHONY: help db migrate seed dev

.DEFAULT_GOAL := help

help: ## List available commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

db: ## Start Postgres and wait until it accepts connections
	docker compose up -d --wait db

migrate: db ## Run migrations
	uv run alembic upgrade head

seed: migrate ## Run seeds
	uv run python scripts/seed.py

dev: migrate ## Run the API in dev modee
	uv run fastapi dev
