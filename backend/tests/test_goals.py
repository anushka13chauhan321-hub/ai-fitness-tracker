"""Goal endpoint tests."""


def _make(client, headers, **overrides):
    payload = {
        "target_weight": 70.0,
        "target_calories": 2200,
        "target_water": 2500,
        "target_workouts_per_week": 4,
        "target_steps": 8000,
        "deadline": "2026-12-31",
        "status": "active",
    }
    payload.update(overrides)
    return client.post("/api/v1/goals", json=payload, headers=headers)


def test_goals_require_auth(client):
    assert client.get("/api/v1/goals").status_code == 401


def test_goal_crud(client, auth_headers):
    created = _make(client, auth_headers)
    assert created.status_code == 201, created.text
    gid = created.json()["id"]
    assert created.json()["status"] == "active"

    got = client.get(f"/api/v1/goals/{gid}", headers=auth_headers)
    assert got.status_code == 200

    updated = client.put(
        f"/api/v1/goals/{gid}",
        json={"status": "completed", "target_weight": 68},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"
    assert updated.json()["target_weight"] == 68

    deleted = client.delete(f"/api/v1/goals/{gid}", headers=auth_headers)
    assert deleted.status_code == 204


def test_goal_pagination_and_filter(client, auth_headers):
    for _ in range(3):
        _make(client, auth_headers, status="active")
    _make(client, auth_headers, status="completed")

    resp = client.get(
        "/api/v1/goals", params={"page": 1, "size": 2}, headers=auth_headers
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["size"] == 2
    assert len(body["items"]) == 2
    assert body["total"] >= 4
    assert body["pages"] >= 2

    filtered = client.get(
        "/api/v1/goals", params={"status": "completed"}, headers=auth_headers
    )
    assert all(g["status"] == "completed" for g in filtered.json()["items"])


def test_goal_requires_a_target(client, auth_headers):
    resp = client.post(
        "/api/v1/goals",
        json={"status": "active"},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_goal_ownership(client, auth_headers, second_auth_headers):
    gid = _make(client, auth_headers).json()["id"]
    resp = client.get(f"/api/v1/goals/{gid}", headers=second_auth_headers)
    assert resp.status_code == 404
