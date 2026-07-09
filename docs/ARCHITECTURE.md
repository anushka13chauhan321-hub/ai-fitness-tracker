# Architecture

The AI Fitness Tracker is a two-tier web application: a React single-page app
talking to a FastAPI backend backed by PostgreSQL.

```mermaid
flowchart TB
    subgraph Client
        SPA["React SPA (Vite + Tailwind)<br/>Auth · Trackers · Analytics · AI · Reports · Admin"]
    end
    subgraph Server["FastAPI Backend"]
        R["API Router (/api/v1)"]
        subgraph Layers
            RT["Routes (HTTP)"]
            SV["Services (business logic)"]
            CR["CRUD (data access)"]
            MD["SQLAlchemy Models"]
        end
        DEP["Deps: JWT auth · admin guard · rate limit"]
    end
    DB[("PostgreSQL")]
    FS[["Uploaded avatars<br/>(volume)"]]

    SPA -- "HTTPS + Bearer JWT" --> R
    R --> DEP --> RT --> SV --> CR --> MD --> DB
    SV -- "reportlab / openpyxl" --> RPT["PDF / CSV / Excel"]
    RT -.-> FS
```

## Request lifecycle

1. The SPA stores a JWT in `localStorage` and attaches it as a `Bearer` token on
   every request (axios interceptor).
2. FastAPI dependencies validate the token (`get_current_active_user`), enforce
   admin rights where needed (`get_current_admin`), and apply rate limiting on
   sensitive auth endpoints.
3. Routes delegate to a **service** layer (business logic, ownership checks),
   which uses **CRUD** helpers over **SQLAlchemy** models.
4. All user-owned queries are scoped by `user_id`, so users only see their data.

## Layering convention (per resource)

`models/ → schemas/ → crud/ → services/ → api/routes/`

## Modules

- **Module 1** — Auth & foundation (register/login/JWT, config, DB session).
- **Module 2** — Activity tracking (workouts, diet, water, weight, daily summary).
- **Module 3** — Goals, BMI/BMR, analytics, upgraded dashboard, charts, dark mode.
- **Module 4** — AI assistant, reports, reminders, profile, admin, security, deploy.

Module 4 adds new tables (`user_accounts`, `reminders`, `notification_settings`,
`auth_tokens`, `audit_logs`) rather than altering earlier tables, keeping the
original modules untouched.
