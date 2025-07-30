# Docker Setup with Shared Package Support

This guide explains how to run the lakehouse services in Docker with support for the shared utilities package.

## Quick Start

### 1. Build and Run All Services
```bash
# Build all services (includes shared package)
make docker-build

# Run all services
make up
```

### 2. Development Mode
```bash
# Run with live reload (shared package mounted as volume)
make up
```

## Architecture

### Shared Package Integration
- **Build Context**: Docker builds from monorepo root (`..`) to access `shared/` directory
- **Shared Package**: Copied into each service container and installed as editable package
- **Development**: Shared package mounted as volume for live reload
- **Production**: Shared package installed as regular package

### Service Structure
```
lakehouse-monorepo/
├── shared/                    # Shared utilities
│   ├── utils/
│   │   └── decorators.py     # Error handling decorators
│   └── setup.py
├── services/
│   ├── catalog/              # Catalog service
│   │   ├── Dockerfile
│   │   └── app/
│   └── explorer/             # Explorer service
│       ├── Dockerfile
│       └── app/
└── infra/
    └── docker-compose.yml
```

## Docker Configuration

### Docker Compose
```yaml
services:
  catalog:
    build:
      context: ..              # Build from monorepo root
      dockerfile: services/catalog/Dockerfile
    volumes:
      - ../services/catalog:/code
      - ../shared:/code/shared  # Mount shared for dev
```

### Dockerfile (Catalog Service)
```dockerfile
FROM base AS dev
# Copy shared package first
COPY shared /code/shared
# Copy service code
COPY services/catalog /code
# Install shared package in editable mode
RUN pip install -e /code/shared
```

## Development Workflow

### Local Development
```bash
# Setup development environment
./scripts/dev-setup.sh

# Run services locally
make catalog
make explorer
```

### Docker Development
```bash
# Build and run in Docker
make up

# Rebuild if shared package changes
make rebuild
```

### Production Build
```bash
# Build production images
docker compose -f infra/docker-compose.yml build --target prod
```

## Troubleshooting

### Shared Package Not Found
```bash
# Rebuild containers to include shared package changes
make rebuild

# Check if shared package is installed
docker compose exec catalog python -c "import shared.utils.decorators; print('OK')"
```

### Import Errors
```bash
# Verify shared package installation
docker compose exec catalog pip list | grep shared

# Check Python path
docker compose exec catalog python -c "import sys; print(sys.path)"
```

### Volume Mount Issues
```bash
# Check if shared directory is mounted
docker compose exec catalog ls -la /code/shared

# Restart containers
make down && make up
```

## Environment Variables

### Development
- `EXPLORER_PORT`: Explorer service port (default: 8000)
- `CATALOG_PORT`: Catalog service port (default: 8001)

### Docker
- `POETRY_VERSION`: Poetry version (default: 1.8.4)
- `PYTHONUNBUFFERED`: Python output buffering (default: 1)

## Commands Reference

### Make Targets
```bash
make up              # Build and run all services
make down            # Stop all services
make rebuild         # Rebuild all containers
make logs            # View logs
make docker-build    # Build containers only
make docker-up       # Run containers only
```

### Docker Compose
```bash
# Build specific service
docker compose -f infra/docker-compose.yml build catalog

# Run specific service
docker compose -f infra/docker-compose.yml up catalog

# View logs
docker compose -f infra/docker-compose.yml logs -f catalog
```

## Best Practices

### 1. Shared Package Development
- Make changes to `shared/` directory
- Rebuild containers: `make rebuild`
- Or restart for live reload: `make down && make up`

### 2. Service Development
- Make changes to service code
- Live reload works automatically in dev mode
- Rebuild for production: `docker compose build --target prod`

### 3. Dependency Management
- Add dependencies to service's `pyproject.toml`
- Add shared dependencies to `shared/setup.py`
- Rebuild containers after dependency changes

### 4. Testing
```bash
# Run tests in Docker
docker compose exec catalog poetry run pytest
docker compose exec explorer poetry run pytest
```

## Performance Tips

### 1. Build Cache
- Shared package is copied first to leverage Docker layer caching
- Service-specific changes don't invalidate shared package layers

### 2. Volume Mounts
- Shared package mounted as volume in development
- Changes to shared code are immediately available

### 3. Multi-stage Builds
- `dev` target: Includes development dependencies and editable shared package
- `prod` target: Minimal dependencies and regular shared package installation 