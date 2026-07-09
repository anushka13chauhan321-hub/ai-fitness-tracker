"""Security-flow tests: refresh, verification, password reset, rate limit."""
from app.core.rate_limit import RateLimiter


def test_refresh_flow(client, auth_headers):
    pair = client.post("/api/v1/auth/refresh-token", headers=auth_headers)
    assert pair.status_code == 200, pair.text
    refresh = pair.json()["refresh_token"]

    new = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert new.status_code == 200
    assert new.json()["access_token"]

    bad = client.post("/api/v1/auth/refresh", json={"refresh_token": "nope"})
    assert bad.status_code == 401


def test_email_verification(client, auth_headers):
    req = client.post("/api/v1/auth/request-verification", headers=auth_headers)
    assert req.status_code == 200, req.text
    token = req.json()["token"]

    ver = client.post("/api/v1/auth/verify-email", json={"token": token})
    assert ver.status_code == 200

    # Token cannot be reused.
    again = client.post("/api/v1/auth/verify-email", json={"token": token})
    assert again.status_code == 400

    prof = client.get("/api/v1/profile", headers=auth_headers)
    assert prof.json()["is_verified"] is True


def test_forgot_and_reset_password(client):
    import uuid
    email = f"reset_{uuid.uuid4().hex[:8]}@example.com"
    client.post("/api/v1/auth/register", json={
        "full_name": "Reset User", "email": email, "password": "password123"
    })

    forgot = client.post("/api/v1/auth/forgot-password", json={"email": email})
    assert forgot.status_code == 200, forgot.text
    token = forgot.json()["token"]

    reset = client.post("/api/v1/auth/reset-password", json={
        "token": token, "new_password": "brandnewpass123"
    })
    assert reset.status_code == 200

    # New password works.
    login = client.post("/api/v1/auth/login", data={
        "username": email, "password": "brandnewpass123"
    })
    assert login.status_code == 200


def test_forgot_password_unknown_email(client):
    # Anti-enumeration: unknown emails still return 200, but with no token.
    r = client.post("/api/v1/auth/forgot-password", json={
        "email": "doesnotexist@example.com"
    })
    assert r.status_code == 200
    assert r.json()["token"] == ""


def test_rate_limiter_unit():
    from fastapi import HTTPException

    class FakeClient:
        host = "1.2.3.4"

    class FakeReq:
        client = FakeClient()

        class url:
            path = "/x"

    limiter = RateLimiter(max_requests=2, window_seconds=60)
    req = FakeReq()
    limiter.check(req)
    limiter.check(req)
    try:
        limiter.check(req)
        assert False, "expected rate limit"
    except HTTPException as e:
        assert e.status_code == 429
