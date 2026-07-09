"""Profile management tests."""


def test_profile_requires_auth(client):
    assert client.get("/api/v1/profile").status_code == 401


def test_get_and_update_profile(client, auth_headers):
    r = client.get("/api/v1/profile", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["is_admin"] is False

    upd = client.put("/api/v1/profile", json={
        "full_name": "New Name", "height_cm": 178, "age": 27,
        "gender": "female", "activity_level": "light", "bio": "Hi"
    }, headers=auth_headers)
    assert upd.status_code == 200, upd.text
    body = upd.json()
    assert body["full_name"] == "New Name"
    assert body["height_cm"] == 178
    assert body["gender"] == "female"
    assert body["bio"] == "Hi"


def test_change_password(client, auth_headers):
    ok = client.post("/api/v1/profile/change-password", json={
        "current_password": "password123", "new_password": "newpassword456"
    }, headers=auth_headers)
    assert ok.status_code == 200, ok.text

    bad = client.post("/api/v1/profile/change-password", json={
        "current_password": "wrongpass", "new_password": "anotherpass789"
    }, headers=auth_headers)
    assert bad.status_code == 400


def test_picture_upload(client, auth_headers):
    png = (b"\x89PNG\r\n\x1a\n" + b"0" * 64)
    r = client.post(
        "/api/v1/profile/picture",
        files={"file": ("avatar.png", png, "image/png")},
        headers=auth_headers,
    )
    assert r.status_code == 200, r.text
    assert r.json()["profile_picture"]


def test_delete_account(client, auth_headers):
    r = client.delete("/api/v1/profile", headers=auth_headers)
    assert r.status_code == 204
    # Token now points at a deleted user.
    assert client.get("/api/v1/profile", headers=auth_headers).status_code == 401
