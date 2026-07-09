# Installation Guide (Local Development)

## Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 14+ (or use Docker for the DB only)

## 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt

cp .env.example .env               # edit DB credentials + SECRET_KEY
# Start Postgres and create the database, then:
alembic upgrade head               # applies 0001 → 0004
uvicorn app.main:app --reload      # http://localhost:8000  (docs at /docs)
```

Run the test suite (uses SQLite, no DB required):

```bash
python -m pytest
```

## 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env               # VITE_API_BASE_URL=http://localhost:8000/api/v1
npm run dev                        # http://localhost:5173
```

## 3. First run
1. Register a user in the UI.
2. Visit **Profile** and fill in height/age/gender for BMI/BMR-based AI diet targets.
3. Visit **Admin** and click *Claim admin access* to become the first admin.
