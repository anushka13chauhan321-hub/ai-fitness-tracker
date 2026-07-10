# AI Fitness Tracker — Project Documentation

> A complete, production-deployed full-stack fitness tracking web application.

**Live app:** https://fitness-tracker-ryzc.onrender.com
**Repository:** https://github.com/anushka13chauhan321-hub/ai-fitness-tracker

| | |
|---|---|
| **Type** | Full-stack web application (SPA + REST API + relational DB) |
| **Frontend** | React 18 · Vite · Tailwind CSS · React Router · Chart.js |
| **Backend** | FastAPI · SQLAlchemy 2 · Alembic · Pydantic v2 · JWT auth |
| **Database** | PostgreSQL |
| **Deployment** | Docker · Render (managed Postgres + single web service) · GitHub Actions CI |
| **Tests** | 61 backend (pytest) · 18 frontend (Vitest) — all passing |

This document answers four questions: **what** it is, **why** it was built, **how** it works, and **how** to use, maintain, and extend it. Deep-dive references live in [`docs/`](docs/).

![AI Fitness Tracker — dashboard](docs/images/dashboard.png)

> _The dashboard: a live daily overview — current vs. target weight, calories in/out, water, workouts, weekly/monthly progress, and a goal-completion ring._

---

## 1. What is the project?

The **AI Fitness Tracker** is a web app where a user can register, log their daily
fitness activity, set goals, and receive insights and AI-style recommendations —
all from a single dashboard. It is a complete product: authentication, per-user
data, charts, exportable reports, an admin panel, dark mode, and a live public
deployment.

### Features

| Area | What it does |
|------|--------------|
| **Authentication** | Register / login with JWT; passwords hashed with bcrypt; per-user data isolation |
| **Activity trackers** | Full CRUD for **Workouts**, **Diet**, **Water**, and **Weight**, each with search, date filters, and validation |
| **Dashboard** | Live daily overview — calories burned/consumed, water, workouts, current vs target weight, activity score, progress bars, goal-completion doughnut |
| **Goals** | Paginated goal CRUD with status (active/completed/abandoned) and multiple target types (weight, calories, water, workouts/week, steps, deadline) |
| **Health metrics** | BMI, BMI category, BMR (Mifflin–St Jeor), recommended calories/water, healthy-weight range |
| **Analytics** | 8 Chart.js charts on real data — weight trend, calories in/out, water & workout frequency, weekly/monthly summaries |
| **AI Coach** | Rule-based recommendations for workouts, diet (calories + macros), tips, rest-day advice, and goal suggestions, personalized from the user's profile & history |
| **Reports** | Export weekly/monthly/yearly reports as **PDF**, **CSV**, or **Excel** |
| **Reminders** | CRUD reminders (workout/water/meal/weight/goal) + per-category notification settings |
| **Profile** | Edit profile (height/age/gender/activity), change password, upload avatar, delete account |
| **Admin panel** | Role-guarded stats, user management (activate/deactivate/delete), and audit logs |
| **UX** | Responsive layout, mobile drawer, dark mode (persisted), toasts, loading skeletons, error + retry states |

<p align="center">
  <img src="docs/images/login.png" width="72%" alt="Sign-in screen" /><br/>
  <em>The sign-in screen (React + Tailwind), served from the same FastAPI origin in production.</em>
</p>

---

## 2. Why was it built?

It was built as a **realistic, end-to-end full-stack project** — the kind that
demonstrates every layer of modern web development working together, not just an
isolated tutorial feature.

**The problem it solves.** People who track fitness usually juggle several apps or
spreadsheets for workouts, diet, water, and weight. This app unifies them, then
adds value on top: it computes health metrics (BMI/BMR), turns raw logs into
**analytics and charts**, tracks **goals**, and gives **personalized
recommendations** — one place to log, measure, and improve.

**Why this way.** The project was deliberately built to be **production-grade**,
not a toy:

- **Layered, testable architecture** so features are easy to add and reason about.
- **Security first** — JWT auth, per-user data isolation, rate limiting, audit logs.
- **Automated tests + CI** so changes stay safe.
- **Containerized & deployable** with one command / one Blueprint, and actually
  deployed to a live public URL.

It grew in four modules, each building on the last:

1. **Foundation** — project structure, auth (register/login/JWT), app shell.
2. **Activity tracking** — workouts, diet, water, weight, daily summary.
3. **Goals, metrics, analytics** — BMI/BMR, charts, upgraded dashboard, dark mode.
4. **AI assistant, reports, reminders, profile, admin, security, deployment.**

---

## 3. How does it work?

### Big picture

A React single-page app talks to a FastAPI backend over HTTPS with a JWT, and the
backend persists everything in PostgreSQL. In production, **one Docker image serves
both the API and the built SPA on the same origin** (so there is no CORS or
cross-service URL wiring).

```
   Browser ──HTTPS + Bearer JWT──▶  FastAPI service (Render)
   (React SPA)                        • /api/v1/*   → REST API
                                      • /uploads/*  → uploaded avatars
                                      • everything else → SPA (index.html)
                                              │
                                              ▼
                                      PostgreSQL (managed)
```

Full diagram & request lifecycle: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

```mermaid
flowchart TB
    B["Browser — React SPA (Vite + Tailwind)"]
    B -- "HTTPS + Bearer JWT" --> API
    subgraph S["FastAPI service on Render — single origin"]
        API["/api/v1/* — REST API"]
        UP["/uploads/* — avatars"]
        SPA["other paths → SPA index.html"]
    end
    API --> DB[("PostgreSQL — managed")]
```

### Request lifecycle

1. On login/register the SPA stores a JWT in `localStorage`; an axios interceptor
   attaches it as `Authorization: Bearer <token>` on every request.
2. FastAPI dependencies validate the token (`get_current_active_user`), enforce
   admin rights where needed (`get_current_admin`), and rate-limit sensitive
   auth endpoints.
3. Each route delegates to a **service** (business logic + ownership checks), which
   uses **CRUD** helpers over **SQLAlchemy models**.
4. Every user-owned query is scoped by `user_id`, so users only ever see their own
   data (cross-user access returns 404).

### Backend layering (per resource)

```
models/  →  schemas/  →  crud/  →  services/  →  api/routes/  →  api/router.py
(tables)   (validation) (queries) (logic+auth)  (HTTP)          (mount /api/v1)
```

### Data model

12 tables. `users` is the root; `user_accounts` extends it 1:1 (admin/verify/profile
fields); workouts, diets, water, weight, goals, reminders hang off the user; plus
`notification_settings`, `auth_tokens`, `audit_logs`. Full ER diagram:
[`docs/ER_DIAGRAM.md`](docs/ER_DIAGRAM.md).

```mermaid
erDiagram
    USERS ||--|| USER_ACCOUNTS : "extends 1:1"
    USERS ||--o{ WORKOUTS : logs
    USERS ||--o{ DIETS : logs
    USERS ||--o{ WATER_INTAKES : logs
    USERS ||--o{ WEIGHT_ENTRIES : logs
    USERS ||--o{ GOALS : sets
    USERS ||--o{ REMINDERS : schedules
    USERS ||--|| NOTIFICATION_SETTINGS : configures
    USERS ||--o{ AUTH_TOKENS : "verify / reset"
    USERS ||--o{ AUDIT_LOGS : acts
```

### Key mechanisms

- **Auth** — JWT (HS256) signed with `SECRET_KEY`; bcrypt password hashing.
- **Health metrics** — BMI and BMR via the **Mifflin–St Jeor** equation; TDEE by
  activity level drives recommended calories/water.
- **AI Coach** — a **deterministic, rule-based** engine that reads the user's
  profile, latest weight, recent workout/diet/water history, active goal, and
  computed BMI/BMR to produce recommendations (no external LLM, so it's fast and
  free).
- **Analytics** — endpoints return **zero-filled daily series** so charts render
  cleanly even with sparse data.
- **Reports** — generated server-side with **reportlab** (PDF, with a chart),
  **openpyxl** (Excel), or CSV, streamed as a file download.
- **Deployment** — the combined [`Dockerfile`](Dockerfile) builds the SPA with
  `VITE_API_BASE_URL=/api/v1` (relative → same origin), copies `dist/` to
  `/app/static`, and [`main.py`](backend/app/main.py) serves it with an SPA
  fallback. On start the container runs `alembic upgrade head` then uvicorn
  (with `--proxy-headers` so client IPs are correct behind Render's proxy).

### Repository structure

```
ai-fitness-tracker/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app: CORS, routers, /uploads, SPA fallback
│   │   ├── core/             # config (settings), security (JWT/bcrypt), rate limit
│   │   ├── db/               # engine/session, declarative base
│   │   ├── models/           # SQLAlchemy models (tables)
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── crud/             # data-access helpers
│   │   ├── services/         # business logic + ownership checks
│   │   └── api/              # deps (auth guards) + routes/ (HTTP endpoints)
│   ├── alembic/              # migrations 0001 → 0005
│   ├── tests/                # 61 pytest tests (SQLite, no DB needed)
│   └── requirements*.txt
├── frontend/
│   └── src/
│       ├── api/              # one axios module per resource
│       ├── context/          # Auth, Theme, Toast providers
│       ├── components/        # Navbar, Sidebar, Layout, Modal, charts, ui
│       ├── pages/             # one page per feature (Dashboard, trackers, ...)
│       └── lib/               # helpers (errors, navItems, chartSetup, assetUrl)
├── Dockerfile                # combined SPA+API image (used by Render)
├── docker-compose.yml        # alternative multi-service stack
├── render.yaml               # Render Blueprint (Postgres + web service)
├── docs/                     # INSTALL, DEPLOY, API, ARCHITECTURE, ER_DIAGRAM
└── DOCUMENTATION.md          # this file
```

API endpoint reference (47 endpoints): [`docs/API.md`](docs/API.md).

---

## 4. How can someone use, maintain, and extend it?

### A. Use it

**As an end user (live app):**
1. Open https://fitness-tracker-ryzc.onrender.com and **register** (the first visit
   after idle takes ~30 s to wake on the free plan).
2. Go to **Profile** and fill in height / age / gender / activity level — this
   powers BMI/BMR and the AI diet targets.
3. Log **workouts, diet, water, weight**; set a **goal**; watch the **Dashboard**
   and **Analytics** update.
4. Try the **AI Coach**, export a **Report**, and set **Reminders**.
5. The first user can become admin: **Admin → Claim admin access**.

**Run it locally:** see [`docs/INSTALL.md`](docs/INSTALL.md). In short —
```bash
# backend
cd backend && python -m venv venv && venv\Scripts\activate   # (Windows)
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env         # set DB creds + SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload      # http://localhost:8000/docs

# frontend
cd frontend && npm install
cp .env.example .env               # VITE_API_BASE_URL=http://localhost:8000/api/v1
npm run dev                        # http://localhost:5173
```

### B. Maintain it

- **Tests** — backend `cd backend && python -m pytest` (61 pass, SQLite, no DB
  needed); frontend `cd frontend && npm run lint && npm test && npm run build`.
  All of this also runs in CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).
- **Database migrations** — after changing a model:
  `alembic revision --autogenerate -m "..."` then `alembic upgrade head`.
- **Configuration** (env vars, see `backend/.env.example`):

  | Var | Purpose |
  |-----|---------|
  | `POSTGRES_*` | Database connection |
  | `SECRET_KEY` | JWT signing secret (use a long random value) |
  | `BACKEND_CORS_ORIGINS` | Allowed origins (empty for same-origin deploy) |
  | `DEBUG` | **`false` in production.** `true` (dev/test only) echoes reset tokens and relaxes rate limiting |
  | `WEB_CONCURRENCY` | uvicorn workers (1 keeps the in-memory rate limiter consistent) |

- **Deploy / redeploy** — the repo is a Render Blueprint with auto-deploy:
  **push to `main` → Render rebuilds and redeploys automatically.** Details and
  the Docker Compose / VPS alternatives: [`docs/DEPLOY.md`](docs/DEPLOY.md).
- **Security posture** — production runs `DEBUG=false`: password-reset tokens are
  never returned in API responses, and login/register/refresh/forgot are rate
  limited. Passwords are bcrypt-hashed; sensitive actions are audit-logged.
- **Known limitations & production checklist** (in [`docs/DEPLOY.md`](docs/DEPLOY.md)):
  free-tier cold starts; avatar uploads are ephemeral unless a persistent disk /
  object store is added; free Postgres expires (~90 days); wire an email provider
  to fully enable email verification & password reset; back the rate limiter with
  Redis if you scale past one worker.

### C. Extend it — add a new feature (worked example)

The layered pattern makes adding a resource mechanical. To add, say, a **"Sleep"**
tracker:

**Backend**
1. `models/sleep.py` — SQLAlchemy model with `user_id` FK.
2. `schemas/sleep.py` — `SleepBase` / `Create` / `Update` / `Read` Pydantic schemas.
3. `crud/sleep.py` — create/list/get/update/delete queries.
4. `services/sleep_service.py` — business logic + ownership checks (filter by `user_id`).
5. `api/routes/sleep.py` — the HTTP endpoints (guarded by `get_current_active_user`).
6. Register the router in `api/router.py`.
7. `alembic revision --autogenerate -m "add sleep"` → `alembic upgrade head`.
8. Add a test in `tests/`.

**Frontend**
1. `src/api/sleepApi.js` — axios calls to `/sleep`.
2. `src/pages/SleepTracker.jsx` — the page (copy an existing tracker like
   `WaterTracker.jsx`).
3. Add the `<Route>` in `src/App.jsx` and an entry in `src/lib/navItems.js`.

**Ideas for larger extensions:** wire a real email provider (verification/reset),
swap the rule-based coach for an LLM, add social/leaderboard features, a mobile
client against the same API, or push notifications for reminders.

---

## Documentation index

| Doc | Contents |
|-----|----------|
| [DOCUMENTATION.md](DOCUMENTATION.md) | This overview (what / why / how / use-maintain-extend) |
| [docs/INSTALL.md](docs/INSTALL.md) | Local development setup |
| [docs/DEPLOY.md](docs/DEPLOY.md) | Deployment (Render, Docker Compose, manual) + checklist |
| [docs/API.md](docs/API.md) | REST API reference (all endpoints) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture, request lifecycle, layering |
| [docs/ER_DIAGRAM.md](docs/ER_DIAGRAM.md) | Entity-relationship diagram (all tables) |
| [README.md](README.md) | Module-by-module build notes |
