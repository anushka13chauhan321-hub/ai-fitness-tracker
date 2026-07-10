"""Shared pytest fixtures.

Uses a file-based SQLite database and overrides the `get_db` dependency so the
test suite runs without a live PostgreSQL server.
"""
import os
import tempfile

# Tests run in debug mode so the reset/verify flows can read the echoed token and
# endpoint rate limiting is skipped (the suite registers many users quickly). Must
# be set before app config is imported. The RateLimiter unit test hits the limiter
# directly, so it still verifies enforcement.
os.environ["DEBUG"] = "true"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base  # imports all models
from app.db.session import get_db
from app.main import app

# A temporary SQLite file (shared across connections in the test process).
_db_fd, _db_path = tempfile.mkstemp(suffix=".db")
TEST_DATABASE_URL = f"sqlite:///{_db_path}"

engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture(scope="session", autouse=True)
def _setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    # Dispose the engine so its pooled connections release the SQLite file
    # handle; otherwise os.unlink fails on Windows (WinError 32).
    engine.dispose()
    os.close(_db_fd)
    try:
        os.unlink(_db_path)
    except (PermissionError, FileNotFoundError):
        pass


@pytest.fixture()
def client():
    return TestClient(app)


def _register_and_token(client, email: str) -> str:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": "password123",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def auth_headers(client):
    """Register a fresh user and return Authorization headers."""
    import uuid

    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    token = _register_and_token(client, email)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def second_auth_headers(client):
    """A second, different user for ownership-isolation tests."""
    import uuid

    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    token = _register_and_token(client, email)
    return {"Authorization": f"Bearer {token}"}
