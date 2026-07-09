"""Workout endpoint tests: CRUD, search, filter, validation, ownership."""


def _make(client, headers, **overrides):
    payload = {
        "exercise_name": "Bench Press",
        "category": "strength",
        "sets": 3,
        "reps": 10,
        "weight": 60.0,
        "duration_minutes": 30,
        "calories_burned": 200.0,
        "notes": "felt good",
        "workout_date": "2026-01-10",
    }
    payload.update(overrides)
    return client.post("/api/v1/workouts", json=payload, headers=headers)


def test_create_and_get_workout(client, auth_headers):
    resp = _make(client, auth_headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["exercise_name"] == "Bench Press"
    assert body["id"] > 0

    got = client.get(f"/api/v1/workouts/{body['id']}", headers=auth_headers)
    assert got.status_code == 200
    assert got.json()["id"] == body["id"]


def test_update_workout(client, auth_headers):
    created = _make(client, auth_headers).json()
    resp = client.put(
        f"/api/v1/workouts/{created['id']}",
        json={"reps": 12, "calories_burned": 250.0},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["reps"] == 12
    assert resp.json()["calories_burned"] == 250.0


def test_delete_workout(client, auth_headers):
    created = _make(client, auth_headers).json()
    resp = client.delete(
        f"/api/v1/workouts/{created['id']}", headers=auth_headers
    )
    assert resp.status_code == 204
    missing = client.get(
        f"/api/v1/workouts/{created['id']}", headers=auth_headers
    )
    assert missing.status_code == 404


def test_search_and_filter(client, auth_headers):
    _make(client, auth_headers, exercise_name="Squat", category="legs")
    _make(client, auth_headers, exercise_name="Deadlift", category="legs")
    _make(client, auth_headers, exercise_name="Bench Press", category="strength")

    # search
    resp = client.get(
        "/api/v1/workouts", params={"search": "squat"}, headers=auth_headers
    )
    names = [w["exercise_name"] for w in resp.json()]
    assert "Squat" in names
    assert "Bench Press" not in names

    # filter by category
    resp = client.get(
        "/api/v1/workouts", params={"category": "legs"}, headers=auth_headers
    )
    cats = {w["category"] for w in resp.json()}
    assert cats == {"legs"}


def test_validation_rejects_negative(client, auth_headers):
    resp = _make(client, auth_headers, sets=-1)
    assert resp.status_code == 422


def test_ownership_isolation(client, auth_headers, second_auth_headers):
    created = _make(client, auth_headers).json()
    # Second user cannot access the first user's workout.
    resp = client.get(
        f"/api/v1/workouts/{created['id']}", headers=second_auth_headers
    )
    assert resp.status_code == 404
