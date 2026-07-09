"""Every Module 2 endpoint must require a valid JWT."""
import pytest

PROTECTED_GET = [
    "/api/v1/workouts",
    "/api/v1/diets",
    "/api/v1/water",
    "/api/v1/weights",
    "/api/v1/dashboard/summary",
]


@pytest.mark.parametrize("path", PROTECTED_GET)
def test_requires_auth(client, path):
    resp = client.get(path)
    assert resp.status_code == 401


def test_health_is_public(client):
    resp = client.get("/health")
    assert resp.status_code == 200
