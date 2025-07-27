# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder
ENV POETRY_VERSION=1.8.3 POETRY_HOME=/opt/poetry \
    PATH="/opt/poetry/bin:$PATH" PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN python -m pip install --upgrade pip && pip install "poetry==${POETRY_VERSION}"
WORKDIR /build
COPY pyproject.toml poetry.lock* ./
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes

FROM python:3.12-slim
WORKDIR /app
RUN python -m pip install --upgrade pip
COPY --from=builder /build/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
ENV PORT=8001
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
