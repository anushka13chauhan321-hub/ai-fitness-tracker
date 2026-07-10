# AI Fitness Tracker

Full-stack fitness tracking application.

**Stack:** React + Vite + Tailwind (frontend) · FastAPI + SQLAlchemy (backend) · PostgreSQL · JWT auth · Alembic migrations.

📖 **Full documentation:** [DOCUMENTATION.md](DOCUMENTATION.md) — what the project is, why it was built, how it works, and how to use / maintain / extend it.
🌐 **Live demo:** https://fitness-tracker-ryzc.onrender.com

> This is the **foundation** build: project structure, authentication (register/login/JWT), and the core UI shell (login, register, dashboard, navbar, sidebar). Workout, Diet, Analytics, and AI features are intentionally **not** implemented yet.

---

## Project structure

```
ai-fitness-tracker/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + CORS + router mount
│   │   ├── core/               # config (settings) + security (hash, JWT)
│   │   ├── db/                 # base class, engine/session, metadata
│   │   ├── models/             # SQLAlchemy models (User)
│   │   ├── schemas/            # Pydantic schemas (User, Token)
│   │   ├── crud/               # DB access functions
│   │   └── api/                # deps + routers (auth)
│   ├── alembic/                # migration environment
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── api/                # axios instance w/ JWT interceptor
    │   ├── context/            # AuthContext
    │   ├── components/         # Navbar, Sidebar, Layout, ProtectedRoute
    │   └── pages/              # Login, Register, Dashboard
    ├── package.json
    └── .env.example
```

---

## Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then edit values (esp. SECRET_KEY)
```

Make sure PostgreSQL is running and the database from your `.env` exists:

```bash
createdb fitness_db              # or use psql / your GUI
```

Generate a secret key and paste it into `.env`:

```bash
openssl rand -hex 32
```

### Run migrations

```bash
# Create the first migration from the models (run once, or after model changes)
alembic revision --autogenerate -m "create users table"
alembic upgrade head
```

### Start the API

```bash
uvicorn app.main:app --reload
```

- API root: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Auth endpoints

| Method | Path                    | Description                    |
|--------|-------------------------|--------------------------------|
| POST   | `/api/v1/auth/register` | Create account, returns token  |
| POST   | `/api/v1/auth/login`    | OAuth2 form login (username=email) |
| GET    | `/api/v1/auth/me`       | Current user (requires Bearer token) |

---

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env             # points VITE_API_BASE_URL at the backend
npm run dev
```

App runs at http://localhost:5173.

---

## Module 2 — Activity Tracking (built)

Four fully CRUD-able resources, all JWT-protected and scoped to the logged-in user:

| Resource | Endpoints (under `/api/v1`) | List filters |
|----------|------------------------------|--------------|
| Workouts | `GET/POST /workouts`, `GET/PUT/DELETE /workouts/{id}` | `search`, `category`, `date_from`, `date_to` |
| Diet     | `GET/POST /diets`, `GET/PUT/DELETE /diets/{id}` | `search`, `meal_type`, `date_from`, `date_to` |
| Water    | `GET/POST /water`, `GET/PUT/DELETE /water/{id}` | `date_from`, `date_to` |
| Weight   | `GET/POST /weights`, `GET/PUT/DELETE /weights/{id}` | `date_from`, `date_to` |
| Dashboard| `GET /dashboard/summary?day=YYYY-MM-DD` | daily aggregates |

Backend layering: `models/` → `schemas/` → `crud/` → `services/` (ownership + business logic) → `api/routes/`.

Frontend pages: Workout / Diet / Water / Weight trackers, each with add & edit forms,
delete confirmation, search, filters, a responsive table, client-side validation,
loading/error states, and toast notifications. The Dashboard shows today's calories
burned, calories consumed, water intake, and current weight.

### Run backend tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

### Migrations

```bash
alembic upgrade head   # applies 0001_users then 0002_module2
```

## Module 3 — Goals, Health Metrics, Analytics & Dashboard (built)

### Goals (`/api/v1/goals`)
Full CRUD, JWT-protected, user-scoped, **paginated** (`page`, `size`) with a
`status` filter (`active` / `completed` / `abandoned`). Each goal can set any of:
target weight, calories, water, workouts/week, steps, and a deadline. Validation
requires at least one target.

| Method | Path | Notes |
|--------|------|-------|
| GET | `/goals?page=&size=&status=` | Paginated envelope `{items,total,page,size,pages}` |
| POST | `/goals` | Create |
| GET/PUT/DELETE | `/goals/{id}` | Retrieve / update / delete |

### Health metrics (`/api/v1/metrics/calculate`, POST)
Returns **BMI**, BMI category, **body status**, **BMR** (Mifflin-St Jeor),
**recommended calories** (TDEE by activity level), **recommended water**, and the
healthy weight range. Inputs: weight (kg), height (cm), age, gender, activity level.

### Analytics (`/api/v1/analytics/...`)
All JWT-protected, zero-filled daily series for charts.

- `GET /analytics/weekly` — 7-day summary (burned, consumed, net, water, workouts, active days)
- `GET /analytics/monthly` — 30-day summary
- `GET /analytics/workouts?days=` — totals, per-category breakdown, daily series
- `GET /analytics/diet?days=` — calories + macros, per-meal breakdown, daily series
- `GET /analytics/water?days=` — totals + daily series
- `GET /analytics/weight-progress?days=` — start/latest/change/min/max + series (`days=0` = all history)

### Upgraded dashboard (`/api/v1/dashboard/overview`, GET)
Current / target / remaining weight, today's calories burned & consumed, water,
workout counts (today & week), weekly & monthly progress %, composite goal
completion %, and a 0–100 daily activity score. (Module 2's `/dashboard/summary`
is left untouched — this lives in a separate route module.)

### Frontend
New pages: **Goal Tracker** (paginated CRUD + status filter), **BMI Calculator**,
**Analytics** (8 Chart.js charts: weight line, goal doughnut, calories burned/intake
lines, water & workout-frequency bars, weekly dual-line, monthly bar). The
**Dashboard** is upgraded with stat cards, progress bars, and a goal-completion
doughnut. **Dark mode** (persisted, toggle in the navbar) covers the app shell,
shared components, and all Module 3 pages. Loading skeletons, error+retry, and
toasts throughout.

### Migrations

```bash
alembic upgrade head   # applies 0001_users → 0002_module2 → 0003_goals
```

## Module 4 — AI Assistant, Reports, Notifications, Profile, Admin, Security (built)

### AI Fitness Assistant (`/api/v1/ai/...`)
A deterministic, rule-based coach that reads your profile (height/age/gender/
activity), latest weight, workout/diet/water history, active goal, and computed
BMI/BMR. `GET /ai/workout` (focus, intensity, exercises, rest-day flag),
`GET /ai/diet` (BMR/TDEE-based calories + macros + water + sample meals),
`GET /ai/tips` (daily + weekly), and `GET /ai/recommendations` (all of the above
plus goal-achievement suggestions, calorie/water/rest-day recommendations).

### Reports (`/api/v1/reports/{period}?format=`)
Weekly / monthly / yearly reports exported as **PDF** (reportlab, with a chart),
**CSV**, or **Excel** (openpyxl, with an embedded chart). Each includes profile,
workout/diet/water summaries, weight & goal progress, BMI/BMR, and AI recommendations.

### Notifications / Reminders (`/api/v1/reminders`)
CRUD for workout/water/meal/weight/goal reminders (time, frequency, message,
enabled) plus per-category notification settings (`/reminders/settings/me`).

### Profile (`/api/v1/profile`)
View/edit profile (name, bio, height, age, gender, activity level), change
password, upload a profile picture (multipart), and delete the account.

### Admin panel (`/api/v1/admin`)
Role-guarded. `POST /admin/claim` makes the first user an admin. Dashboard stats,
paginated user list with search, activate/deactivate, delete (cascade), and audit
logs.

### Security
Refresh tokens (`/auth/refresh-token`, `/auth/refresh`), email verification,
forgot/reset password, in-memory rate limiting on sensitive endpoints, Pydantic
validation throughout, and audit logging of sensitive actions. *No email server is
wired up, so verification/reset endpoints return the token in the response for
development.*

### Frontend
New pages: **AI Coach**, **Reports**, **Reminders**, **Profile**, **Admin**, and a
**404** page. Adds glassmorphism utilities and animations on top of the existing
dark-mode shell, with loading skeletons, error handling, and toasts.

### Design note — respecting earlier modules
Module 4 does not modify Modules 1–3. Admin/verification/profile fields live in a
new `user_accounts` table (1:1 with `users`); reminders, notification settings,
auth tokens, and audit logs are new tables. User deletion uses a Core `DELETE`
so the database's `ON DELETE CASCADE` removes dependents.

## Deployment

```bash
export SECRET_KEY=$(openssl rand -hex 32)
docker compose up --build -d      # frontend :8080, backend :8000, postgres :5432
```

See `docs/INSTALL.md`, `docs/DEPLOY.md`, `docs/API.md`, `docs/ARCHITECTURE.md`,
and `docs/ER_DIAGRAM.md`. CI runs in `.github/workflows/ci.yml`.

### Migrations

```bash
alembic upgrade head
# 0001_users → 0002_module2 → 0003_goals → 0004_module4 → 0005_perf_indexes
```

## Testing

```bash
# Backend — 61 tests incl. an end-to-end journey (SQLite, no DB required)
cd backend && python -m pytest        # 61 passed, 0 warnings

# Frontend — 18 tests (Vitest + React Testing Library)
cd frontend && npm run lint && npm test && npm run build
```

Backend tests, frontend lint + tests, the production build, and the Docker image
builds all run in CI (`.github/workflows/ci.yml`).

## Audit & production-readiness pass

A full-codebase audit hardened the app:

- **Security** — `/auth/forgot-password` returns `200` for unknown emails (no user
  enumeration); uploaded avatars are served via a safe `StaticFiles` mount.
- **Performance / DB** — collapsed the dashboard's two water queries into one and
  added composite `(user_id, date)` indexes (migration `0005`) backing the
  analytics/dashboard range scans.
- **UI/UX** — full dark-mode coverage across the auth pages and all four activity
  trackers; `color-scheme` themes native controls automatically.
- **Responsive** — a mobile hamburger + slide-in drawer (the sidebar was hidden
  below `md` with no alternative before).
- **Accessibility** — the modal uses `role="dialog"`/`aria-modal`, closes on Escape
  and backdrop click, locks background scroll, and has labelled controls.
- **Tooling** — ESLint (flat config) added and passing; scoped filters silence
  known third-party warnings while surfacing any from our own code.
- **Bug fixes** — corrected the Excel report's section-header styling; removed dead
  code; displayed uploaded profile pictures (previously stored but unused).
