# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

ENV APP_HOME=/code \
    NODE_VERSION=22.15.1 \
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

COPY ./pyproject.toml ./poetry.lock /code/

FROM base AS dev

RUN poetry install --no-ansi --with dev,test && rm -rf $POETRY_CACHE_DIR

# Copy source code for development and testing
COPY . $APP_HOME

FROM base AS prod

COPY . $APP_HOME

RUN poetry install --no-ansi && rm -rf $POETRY_CACHE_DIR

EXPOSE 8001

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
