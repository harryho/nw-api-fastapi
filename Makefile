POETRY=poetry
RUN=$(POETRY) run

.PHONY: install lint format test unit integration e2e smoke db-check migrate seed serve

install:
	$(POETRY) install

lint:
	$(RUN) black --check app tests
	$(RUN) isort --check-only app tests
	$(RUN) flake8 app tests
	$(RUN) mypy app
	$(RUN) bandit -q -r app

format:
	$(RUN) black app tests
	$(RUN) isort app tests

unit:
	$(RUN) pytest -m unit

integration:
	$(RUN) pytest -m integration

e2e:
	$(RUN) pytest -m e2e

smoke:
	$(RUN) python scripts/smoke.py

migrate:
	$(RUN) alembic upgrade head

seed:
	$(RUN) python -m app.db.seed

serve:
	$(RUN) uvicorn app.main:app --host 0.0.0.0 --port 8000

db-check:
	$(RUN) python scripts/db_check.py
