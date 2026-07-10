FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System deps for psycopg2 / reportlab
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as a non-root user.
RUN useradd -m appuser && mkdir -p /app/uploads/avatars && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Apply migrations then start the API. Binds $PORT if the platform sets one
# (Render/Heroku), defaulting to 8000 for docker-compose / local use.
# --proxy-headers/--forwarded-allow-ips so request.client.host is the real client
# IP behind a reverse proxy (correct rate-limiting + audit logging).
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1} --proxy-headers --forwarded-allow-ips='*'"]
