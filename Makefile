run:
	python -m uvicorn app.main:app --reload --app-dir src

migrate:
	alembic upgrade head

test:
	pytest

lint:
	ruff check src tests

format:
	ruff format src tests

docker-build:
	docker build -t tickethub .

docker-run:
	docker compose up --build