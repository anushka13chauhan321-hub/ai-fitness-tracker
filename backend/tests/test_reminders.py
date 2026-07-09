"""Reminder + notification-settings tests."""


def test_reminders_require_auth(client):
    assert client.get("/api/v1/reminders").status_code == 401


def test_reminder_crud(client, auth_headers):
    created = client.post("/api/v1/reminders", json={
        "type": "water", "time": "09:30", "frequency": "daily",
        "message": "Drink water", "enabled": True
    }, headers=auth_headers)
    assert created.status_code == 201, created.text
    rid = created.json()["id"]

    listing = client.get("/api/v1/reminders", headers=auth_headers)
    assert any(r["id"] == rid for r in listing.json())

    upd = client.put(f"/api/v1/reminders/{rid}", json={
        "enabled": False, "time": "10:00"
    }, headers=auth_headers)
    assert upd.status_code == 200
    assert upd.json()["enabled"] is False
    assert upd.json()["time"] == "10:00"

    dele = client.delete(f"/api/v1/reminders/{rid}", headers=auth_headers)
    assert dele.status_code == 204


def test_reminder_time_validation(client, auth_headers):
    bad = client.post("/api/v1/reminders", json={
        "type": "workout", "time": "99:99"
    }, headers=auth_headers)
    assert bad.status_code == 422


def test_notification_settings(client, auth_headers):
    r = client.get("/api/v1/reminders/settings/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["workout_enabled"] is True

    upd = client.put("/api/v1/reminders/settings/me", json={
        "water_enabled": False, "email_enabled": True
    }, headers=auth_headers)
    assert upd.status_code == 200
    assert upd.json()["water_enabled"] is False
    assert upd.json()["email_enabled"] is True
