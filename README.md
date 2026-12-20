# Notification Management System
## Features:

### 1. API Authentication

### 2. Notification Management

### 3. Sending notifications

## Pre-Requisites:
- Docker and docker-compose
- Make (optional)
- Port 8000 and 5432 availables
- Generate and copy `serviceAccountKey.json` from firebase to secrets/ folder

## How to run the app:
- `git clone ... && cd notification-system`
##### If you have `make` installed:
- `make up`
- `make seed`

##### If `make` is not installed:
- `cp .env.example .env && docker compose up -d --build --wait`
- `docker compose exec api uv run python scripts/seed.py`

## How to run test and lint:

## Techs: 

- Python
- Alembic
- Sqlalchemy
- Pydantic
- PostgreSQL
- Docker
- firebase
- Twilio