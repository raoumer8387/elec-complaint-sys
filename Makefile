.PHONY: install dev migrate revision seed test cov lint typecheck format up down logs

install:
	pip install -e ".[dev]"

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	alembic upgrade head

revision:
	alembic revision --autogenerate -m "$(MSG)"

seed:
	python -m app.db.seed

test:
	pytest -v

cov:
	pytest --cov=app --cov-report=term-missing --cov-fail-under=80

lint:
	ruff check app tests

format:
	ruff format app tests

typecheck:
	mypy app tests

check: lint typecheck cov

up:
	docker compose up --build

up-tools:
	docker compose --profile tools up --build

down:
	docker compose down -v

logs:
	docker compose logs -f api
