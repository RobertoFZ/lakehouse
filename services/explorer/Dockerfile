# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

ENV APP_HOME=/code \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    POETRY_VERSION=1.8.4 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=0 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

WORKDIR $APP_HOME

# Install Poetry
RUN pip install --upgrade pip \
    && pip install setuptools \
    && pip install packaging \
    && pip install poetry==$POETRY_VERSION

FROM base AS dev

# Copy shared package first
COPY shared /code/shared

# Copy service code
COPY services/explorer /code

# Install shared package in editable mode
RUN pip install -e /code/shared

# Install service dependencies
RUN poetry install --no-ansi --with dev && rm -rf $POETRY_CACHE_DIR

FROM base AS prod

# Copy shared package first
COPY shared /code/shared

# Copy service code
COPY services/explorer /code

# Install shared package
RUN pip install /code/shared

# Install service dependencies
RUN poetry install --no-ansi && rm -rf $POETRY_CACHE_DIR    

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
