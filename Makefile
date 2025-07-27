.PHONY: up down logs rebuild test explorer catalog test-docker test-explorer-docker test-catalog-docker
COMPOSE := @docker compose -f infra/docker-compose.yml

up:
	docker compose -f infra/docker-compose.yml up --build

down:
	docker compose -f infra/docker-compose.yml down -v --remove-orphans

logs:
	docker compose -f infra/docker-compose.yml logs -f --tail=200

rebuild:
	docker compose -f infra/docker-compose.yml build --no-cache

explorer:
	poetry -C services/explorer run uvicorn app.main:app --reload --port 8000

catalog:
	poetry -C services/catalog run uvicorn app.main:app --reload --port 8001

.PHONY: test
test:
	$(COMPOSE) run --rm explorer poetry run pytest $(PYTEST_FLAGS)
	$(COMPOSE) run --rm catalog poetry run pytest $(PYTEST_FLAGS)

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
	poetry -C services/explorer add $(PACKAGE)

poetry_add_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_add_catalog PACKAGE=<package> \n"; \
		exit 1; \
	fi
	poetry -C services/catalog add $(PACKAGE)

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
	poetry -C services/explorer remove $(PACKAGE)

poetry_remove_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_remove_catalog PACKAGE=<package> \n"; \
		exit 1; \
	fi
	poetry -C services/catalog remove $(PACKAGE)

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
	poetry -C services/explorer update $(PACKAGE)

poetry_update_catalog:
	@if [ -z "$(PACKAGE)" ]; then \
		echo "PACKAGE is required."; \
		echo "Usage: make poetry_update_catalog PACKAGE=<package>@<version> \n"; \
		exit 1; \
	fi
	poetry -C services/catalog update $(PACKAGE)

poetry_lock:
	poetry -C services/explorer lock
	poetry -C services/catalog lock

poetry_install:
	poetry -C services/explorer install
	poetry -C services/catalog install