export PYTHONPATH := src
RUN := uv run

.PHONY: install api ui check test

install:
	uv sync
	cd frontend && npm ci

api:
	$(RUN) uvicorn --factory optiroute.api:create_app --port 8000

ui:
	cd frontend && npm run dev

check:
	$(RUN) ruff format --check .
	$(RUN) ruff check .
	$(RUN) mypy
	$(RUN) pytest -q
	cd frontend && npm run lint && npm run typecheck && npm test && npm run build

test:
	$(RUN) pytest -q
