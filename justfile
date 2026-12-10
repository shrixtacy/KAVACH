default: help

help:
	@just --list

dev:
	docker compose -f deploy/compose/docker-compose.yml up --build

down:
	docker compose -f deploy/compose/docker-compose.yml down

test:
	uv run pytest
	pnpm --filter web test
	cargo test --workspace

lint:
	uv run ruff check .
	uv run mypy .
	pnpm --filter web lint
	cargo clippy --workspace -- -D warnings

migrate:
	uv run --package kavach-api alembic upgrade head

gen-client:
	uv run python tools/export_openapi.py > apps/web/openapi.json
	pnpm --filter web openapi-ts
