# Convenience targets for local development.
.PHONY: help install dev-api dev-web test lint build docker up down demo-catalog

help:
	@grep -E '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

install: ## Install backend (venv) and frontend dependencies
	python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
	cd frontend && npm ci

dev-api: ## Run the API with auto-reload on :8000
	cd backend && ../.venv/bin/uvicorn app.main:app --reload --port 8000

dev-web: ## Run the web UI dev server on :5173 (proxies /api to :8000)
	cd frontend && npm run dev

test: ## Run all tests
	cd backend && ../.venv/bin/pytest -q
	cd frontend && npm test

lint: ## Lint and type-check
	cd backend && ../.venv/bin/ruff check app tests && ../.venv/bin/ruff format --check app tests
	cd frontend && npm run typecheck

build: ## Build the web UI into frontend/dist
	cd frontend && npm run build

docker: ## Build the Docker image
	docker build -t orbitrack:latest .

up: ## Start with docker compose
	docker compose up -d --build

down: ## Stop docker compose
	docker compose down

demo-catalog: ## Regenerate the bundled demo catalog
	python3 scripts/generate_demo_catalog.py > backend/app/data/demo_catalog.json
