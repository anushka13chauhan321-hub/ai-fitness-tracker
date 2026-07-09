<#
    AI Fitness Tracker - one-command local dev launcher (Windows / PowerShell).

    Opens two windows: the FastAPI backend (with auto-reload) on :8000 and the
    Vite frontend on :5173. Applies any pending DB migrations before starting the
    API. Requires: the backend venv (backend\venv), frontend deps (npm install),
    and a running PostgreSQL that matches backend\.env.

    Usage:  powershell -ExecutionPolicy Bypass -File .\start.ps1
#>
$ErrorActionPreference = "Stop"
$root     = $PSScriptRoot
$backend  = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$venvPy   = Join-Path $backend "venv\Scripts\python.exe"

# --- sanity checks ---
if (-not (Test-Path $venvPy)) {
    Write-Host "Backend venv not found at $venvPy" -ForegroundColor Red
    Write-Host "Create it:  cd backend; python -m venv venv; .\venv\Scripts\pip install -r requirements.txt"
    exit 1
}
if (-not (Test-Path (Join-Path $frontend "node_modules"))) {
    Write-Host "Frontend deps not installed. Run:  cd frontend; npm install" -ForegroundColor Yellow
}

# --- backend: migrate, then run uvicorn with reload (new window) ---
$backendCmd = "Set-Location '$backend'; " +
              "`$env:PYTHONPATH='$backend'; " +
              "& '$venvPy' -m alembic upgrade head; " +
              "& '$venvPy' -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

# --- frontend: vite dev server (new window) ---
$frontendCmd = "Set-Location '$frontend'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host ""
Write-Host "AI Fitness Tracker starting in two new windows:" -ForegroundColor Green
Write-Host "  Backend API : http://localhost:8000  (docs: /docs)"
Write-Host "  Frontend    : http://localhost:5173"
Write-Host ""
Write-Host "Close those windows (or Ctrl+C in each) to stop the servers."
