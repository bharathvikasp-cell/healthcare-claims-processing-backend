install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

test:
	pytest

run:
	uvicorn app.main:app --reload

migrate:
	alembic upgrade head

seed:
	python -m app.seed.demo_data

compose-up:
	docker compose up --build
