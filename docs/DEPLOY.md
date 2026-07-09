# Deployment Guide

## Option A — Render (recommended)

Deploy with the included [`render.yaml`](../render.yaml) Blueprint. It provisions
a managed PostgreSQL database plus one Docker web service that serves **both** the
REST API and the built React SPA on a **single origin** — so there is no CORS or
cross-service URL wiring to manage.

### Architecture

```
   browser  ─▶  fitness-tracker (Render web service, FastAPI/uvicorn)
                  • /api/v1/*   → REST API
                  • /uploads/*  → uploaded avatars
                  • everything else → SPA index.html
                        │  POSTGRES_* env vars (auto-injected)
                        ▼
                fitness-db (Render managed PostgreSQL)
```

The combined image ([`/Dockerfile`](../Dockerfile)) builds the frontend with
`VITE_API_BASE_URL=/api/v1` (relative → same origin), copies `dist/` into the
backend image at `/app/static`, and [`app/main.py`](../backend/app/main.py) serves
it with an SPA fallback.

### 1. Put the code in a Git repository

Render deploys from Git. This folder isn't a repo yet:

```bash
cd ai-fitness-tracker
git init && git add . && git commit -m "AI Fitness Tracker"
# Create an empty GitHub repo, then:
git remote add origin https://github.com/<you>/ai-fitness-tracker.git
git branch -M main && git push -u origin main
```

`.gitignore` already excludes `.env`, `venv/`, `node_modules/`, and `dist/`, so no
secrets or build artifacts get committed.

### 2. Deploy the Blueprint

1. Render dashboard → **New → Blueprint**.
2. Connect GitHub and select the repo.
3. Render reads `render.yaml` (one Postgres + one web service). Click **Apply**.
4. First deploy runs the Docker build and `alembic upgrade head` on start. When
   live, open the service URL, e.g. `https://fitness-tracker.onrender.com`.

DB credentials are injected from `fitness-db`; `SECRET_KEY` is generated once and
kept stable across deploys.

### 3. First-run admin

The first registered user can claim admin rights:

```bash
curl -X POST https://<your-app>.onrender.com/api/v1/admin/claim \
  -H "Authorization: Bearer <your-access-token>"
```

The **Admin** page (user management + audit logs) then unlocks.

### Free-tier limitations

| Limitation | Detail | Fix |
|---|---|---|
| **Cold starts** | Free web service sleeps after ~15 min idle; next request wakes it (~30 s). | Paid instance, or ping `/health` on a schedule. |
| **Ephemeral uploads** | Avatars live on the container FS and are lost on redeploy. | Uncomment the `disk:` block in `render.yaml` (paid), or use S3/R2. |
| **DB expiry** | Free Postgres is time-limited. | Upgrade the database plan before it expires. |

---

## Option B — Docker Compose (self-hosted / VPS)

The multi-service stack ([`docker-compose.yml`](../docker-compose.yml)) — separate
nginx frontend + backend + Postgres — runs with one command.

```bash
# From the repo root
export SECRET_KEY=$(openssl rand -hex 32)
docker compose up --build -d
```

- Frontend: http://localhost:8080
- Backend API: http://localhost:8000 (proxied at `/api/` through nginx)
- The backend container runs `alembic upgrade head` on start.

Environment variables (see `docker-compose.yml`): `POSTGRES_USER`,
`POSTGRES_PASSWORD`, `POSTGRES_DB`, `SECRET_KEY`, `BACKEND_CORS_ORIGINS`.

Uploaded avatars persist in the `uploads` volume; database data in `pgdata`.
Put a TLS-terminating reverse proxy (Caddy, Traefik, or nginx + certbot) in front
of port 8080 for HTTPS on a real domain.

## Option C — Manual / VM

1. Provision PostgreSQL and create the database.
2. Backend: install requirements, set env vars, run `alembic upgrade head`, then
   serve with a production server, e.g.
   `gunicorn -k uvicorn.workers.UvicornWorker app.main:app`.
3. Frontend: `npm ci && npm run build`, then serve `dist/` behind nginx and proxy
   `/api/` to the backend.

## Production checklist
- [ ] Set a strong random `SECRET_KEY` (Render's Blueprint does this for you).
- [ ] Restrict `BACKEND_CORS_ORIGINS` to your real domain(s) (empty is fine for the
      single-origin Render deploy).
- [ ] Serve over HTTPS (Render provides TLS automatically; else terminate at nginx).
- [ ] Wire an email provider for verification / password-reset tokens.
- [ ] Back the rate limiter with Redis if running multiple backend workers.
- [ ] Configure database backups.
- [ ] Run behind the provided GitHub Actions CI (tests + build + image build).
