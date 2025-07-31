.PHONY: up down logs rebuild test explorer catalog test-docker test-explorer-docker test-catalog-docker seed token install-shared docker-build docker-up
COMPOSE := @docker compose -f infra/docker-compose.yml

up:
	$(COMPOSE) up --build

down:
	$(COMPOSE) down -v --remove-orphans

logs:
	$(COMPOSE) logs -f --tail=200

rebuild:
	$(COMPOSE) build --no-cache

install-shared:
	pip install -e shared/

docker-build:
	$(COMPOSE) build --no-cache

docker-up:
	$(COMPOSE) up

explorer: install-shared
	poetry -C services/explorer run uvicorn app.main:app --reload --port 8000

catalog: install-shared
	poetry -C services/catalog run uvicorn app.main:app --reload --port 8001

seed:
	$(COMPOSE) exec catalog python -m app.utils.seed

token:
	@if [ -z "$(USER_ID)" ]; then \
		echo "USER_ID is required."; \
		echo "Usage: make token USER_ID=<user_id> \n"; \
		exit 1; \
	fi
	$(COMPOSE) exec explorer python -c "import jwt; print(jwt.encode({\"sub\":\"$(USER_ID)\"}, \"devsecret\", algorithm=\"HS256\"))"

.PHONY: test
test:
	$(COMPOSE) run --rm explorer pytest $(PYTEST_FLAGS)
	$(COMPOSE) run --rm catalog pytest $(PYTEST_FLAGS)

test-explorer:
	$(COMPOSE) run --rm explorer pytest $(PYTEST_FLAGS)

test-catalog:
	$(COMPOSE) run --rm catalog pytest $(PYTEST_FLAGS)

.PHONY: poetry
poetry_add:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_add PACKAGE=<package> \n"; \
		exit 1; \
	fi
	@echo "Please specify which service to add the package to:"
	@echo "For explorer: make poetry_add_explorer PACKAGE=<package>"
	@echo "For catalog: make poetry_add_catalog PACKAGE=<package>"

poetry_add_explorer:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_add_explorer PACKAGE=<package> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm explorer poetry add $(PACKAGE)

poetry_add_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_add_catalog PACKAGE=<package> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm catalog poetry add $(PACKAGE)

poetry_remove:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_remove PACKAGE=<package> \n"; \
		exit 1; \
	fi
	@echo "Please specify which service to remove the package from:"
	@echo "For explorer: make poetry_remove_explorer PACKAGE=<package>"
	@echo "For catalog: make poetry_remove_catalog PACKAGE=<package>"

poetry_remove_explorer:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_remove_explorer PACKAGE=<package> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm explorer poetry remove $(PACKAGE)

poetry_remove_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_remove_catalog PACKAGE=<package> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm catalog poetry remove $(PACKAGE)

poetry_update:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_update PACKAGE=<package>@<version> \n"; \
		exit 1; \
	fi
	@echo "Please specify which service to update the package in:"
	@echo "For explorer: make poetry_update_explorer PACKAGE=<package>@<version>"
	@echo "For catalog: make poetry_update_catalog PACKAGE=<package>@<version>"

poetry_update_explorer:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_update_explorer PACKAGE=<package>@<version> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm explorer poetry update $(PACKAGE)

poetry_update_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_update_catalog PACKAGE=<package>@<version> \n"; \
		exit 1; \
	fi
	$(COMPOSE) run --rm catalog poetry update $(PACKAGE)

poetry_lock:
	$(COMPOSE) run --rm catalog poetry lock
	$(COMPOSE) run --rm explorer poetry lock

poetry_install:
	$(COMPOSE) run --rm catalog poetry install
	$(COMPOSE) run --rm explorer poetry install