# Notification Management System
## Features:

:white_check_mark: API Authentication

:white_check_mark: Notification Management

:white_check_mark: Sending notifications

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

## How to run tests locally:
`pytest` is the package that verify testing
- `make test`
## How to run lint locally:
`Ruff` is the package that verify linting and format.<br>
To verify lint:
- `make lint`
- `make lintfix`<br>

To verify format:
- `make format`
- `make formatfix`

## Tech stack: 

- Python
- Alembic
- Sqlalchemy
- Pydantic
- PostgreSQL
- Docker
- firebase (push notifications)
- Twilio (sms notifications)
