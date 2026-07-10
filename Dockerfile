# Combined production image: builds the React SPA and serves it from the FastAPI
# backend on a single origin (no CORS, no cross-service URL wiring). Used by the
# Render Blueprint (render.yaml). Build context is the repo root.
#
#   docker build -t fitness-tracker .
#   docker run -p 8000:8000 --env-file backend/.env fitness-tracker

# ── stage 1: build the frontend ─────────────────────────────────────────────
FROM node:20-alpine AS frontend
WORKDIR /fe
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
# Same-origin: the SPA calls /api/v1 on its own host (served by FastAPI below).
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build           # -> /fe/dist

# ── stage 2: backend + bundled SPA ──────────────────────────────────────────
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STATIC_DIR=/app/static

WORKDIR /app

# System deps for psycopg2 / reportlab / pillow builds.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./
# Drop the built SPA where main.py's STATIC_DIR looks for it.
COPY --from=frontend /fe/dist ./static

# Run as a non-root user.
RUN useradd -m appuser && mkdir -p /app/uploads/avatars && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Apply migrations, then serve. Binds Render's $PORT (defaults to 8000 locally).
# --proxy-headers/--forwarded-allow-ips so request.client.host is the real client
# IP behind Render's proxy (correct rate-limiting + audit logging).
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1} --proxy-headers --forwarded-allow-ips='*'"]
