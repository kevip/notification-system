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

## Decisions taken:

- I implemented the strategy design pattern to split the logic behind sending notifications from different Channels: "sms", "email", "push notifications".
- Along with strategies I also implemented the registry pattern, there is a @register_strategy decorator that register each strategy inside the `src/notification_system/strategies` package.
- Feature-based architecture: the code is grouped by domain(`auth`, `notification_system`) instead of by technical layer. Each feature owns its router, schemas, models, service.... so most changes stay inside one folder.
- Firebase to send push notifications.
- Twilio to implement sms notifications.
- Fastapi-mail to implement mailing notifications.
- Background tasks to send notifications. `POST /notifications` create the notification in database with `pending` status and call the `strategy.notify()` method without waiting for the 3th party notification service. It changes the notification `status` for `sent` or `failed` once the provider finishes the process and row is saved in `delivery_attempt` table.
- I chose background tasks because it needs no extra infraestructure, is enough for this project scope.
- Unit tests with pytest, this library help to create unit tests and generate a report.
- Github actions for CI/CD. Gh provides a solid platform to deploy and create pipelines the project requires: build, test, lint, deploy and many more on every pull request.
- Docker to create containers for api and database. I specified all the instructions in the compose.yaml and Dockerfile files.
- Makefile to provide developers run dev-server, tests, lint and format in a centralized tool.
- Integration with codecovs to see the unit tests metrics that pytest generate. It was easy to integrate with github actions in few steps.
- Soft deletes for `notification` and `user` to persist the rows history instead of being removed.

## Endpoints
- OpenAPI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)