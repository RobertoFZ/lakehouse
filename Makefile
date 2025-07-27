.PHONY: up down logs rebuild test explorer catalog

up:
	docker compose -f infra/docker-compose.yml up -d --build

down:
	docker compose -f infra/docker-compose.yml down -v --remove-orphans

logs:
	docker compose -f infra/docker-compose.yml logs -f --tail=200

rebuild:
	docker compose -f infra/docker-compose.yml build --no-cache

test:
	poetry -C services/explorer run pytest -q
	poetry -C services/catalog  run pytest -q

explorer:
	poetry -C services/explorer run uvicorn app.main:app --reload --port 8000

catalog:
	poetry -C services/catalog run uvicorn app.main:app --reload --port 8001