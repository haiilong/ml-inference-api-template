# syntax=docker/dockerfile:1.7
FROM python:3.12-slim-bookworm

# Pull the uv binary from the official distroless image. No curl or install steps.
COPY --from=ghcr.io/astral-sh/uv:0.11.6 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Install dependencies first so the layer is cached when only source changes.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source. `src/` lands directly in /app so existing
# `from config import settings` style imports keep working.
COPY src/ ./

RUN groupadd --gid 1001 appuser \
    && useradd --uid 1001 --gid 1001 -m -s /bin/bash appuser \
    && mkdir -p /app/models \
    && chown -R appuser:appuser /app /opt/venv

USER appuser

EXPOSE 80

ENTRYPOINT ["/bin/bash", "-c", "exec gunicorn -w ${GUNICORN_WORKERS:-1} -k uvicorn.workers.UvicornWorker -b 0.0.0.0:80 app:app"]
