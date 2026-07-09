"""FastAPI application entrypoint."""
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs",
)

# CORS — allow the React dev server to talk to the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)

# Serve uploaded avatars. StaticFiles resolves paths safely (no traversal).
os.makedirs(os.path.join("uploads", "avatars"), exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME}


# ── Serve the built frontend (single-origin production deploy) ──────────────
# When the SPA has been built into STATIC_DIR (see the combined root Dockerfile),
# serve its files and fall back to index.html for client-side routes. In local
# dev and tests the directory doesn't exist, so this whole block is skipped and
# the API runs standalone exactly as before.
STATIC_DIR = os.environ.get("STATIC_DIR", "static")
if os.path.isdir(STATIC_DIR):
    _INDEX = os.path.join(STATIC_DIR, "index.html")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        # Never let the SPA catch-all shadow the API or uploaded files; let those
        # 404 as JSON/asset misses instead of returning index.html.
        if full_path.startswith(("api/", "uploads/")):
            raise HTTPException(status_code=404)
        candidate = os.path.join(STATIC_DIR, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(_INDEX)
