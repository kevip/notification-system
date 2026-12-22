# Notification Management System
## Features:

### 1. API Authentication

### 2. Notification Management

### 3. Sending notifications

## Pre-Requisites:
- Docker and docker-compose
- Make (optional)
- Port 8000 and 5432 availables
- To have push notifications working, generate and copy `serviceAccountKey.json` from firebase to secrets/ folder
## How to run the app:
- `git clone ... && cd notification-system`

##### If you have `make` installed:
- `make up`
- `make seed`

##### If `make` is not installed:
- `cp .env.example .env`
- `docker compose up -d --build --wait`
- `docker compose exec api uv run python scripts/seed.py`

## Channels Integrations:
- Push (Firebase): 
- SMS (Twilio)
- Email
```
	Without credentials the api works, but sendind notifications end as "failed"
```

## Develop
In order to work in a local environment:
- `cp .en.example .env` and fill in the values
- `make dev`
- `make seed`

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