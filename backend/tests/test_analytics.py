"""Analytics + dashboard overview tests."""

DAY = "2026-04-15"


def _seed(client, headers):
    client.post(
        "/api/v1/workouts",
        json={
            "exercise_name": "Run",
            "category": "cardio",
            "calories_burned": 300,
            "duration_minutes": 40,
            "workout_date": DAY,
        },
        headers=headers,
    )
    client.post(
        "/api/v1/diets",
        json={
            "meal_type": "lunch",
            "food_name": "Bowl",
            "calories": 600,
            "protein": 30,
            "carbohydrates": 70,
            "fats": 20,
            "date": DAY,
        },
        headers=headers,
    )
    client.post(
        "/api/v1/water",
        json={"glasses": 6, "quantity_ml": 1500, "date": DAY},
        headers=headers,
    )
    client.post(
        "/api/v1/weights",
        json={"weight": 75.0, "date": DAY},
        headers=headers,
    )


def test_analytics_require_auth(client):
    for path in [
        "/api/v1/analytics/weekly",
        "/api/v1/analytics/monthly",
        "/api/v1/analytics/workouts",
        "/api/v1/analytics/diet",
        "/api/v1/analytics/water",
        "/api/v1/analytics/weight-progress",
    ]:
        assert client.get(path).status_code == 401


def test_weekly_summary(client, auth_headers):
    _seed(client, auth_headers)
    resp = client.get(
        "/api/v1/analytics/weekly", params={"end": DAY}, headers=auth_headers
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["period"] == "weekly"
    assert len(data["daily"]) == 7
    assert data["calories_burned"] == 300
    assert data["calories_consumed"] == 600
    assert data["water_ml"] == 1500
    assert data["workout_count"] == 1
    assert data["active_days"] == 1


def test_monthly_summary(client, auth_headers):
    _seed(client, auth_headers)
    resp = client.get(
        "/api/v1/analytics/monthly", params={"end": DAY}, headers=auth_headers
    )
    assert resp.status_code == 200
    assert len(resp.json()["daily"]) == 30


def test_workout_stats(client, auth_headers):
    _seed(client, auth_headers)
    resp = client.get(
        "/api/v1/analytics/workouts",
        params={"days": 7, "end": DAY},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_workouts"] == 1
    assert data["total_calories_burned"] == 300
    assert data["total_duration_minutes"] == 40
    assert any(c["label"] == "cardio" for c in data["by_category"])
    assert len(data["daily"]) == 7


def test_diet_and_water_stats(client, auth_headers):
    _seed(client, auth_headers)
    diet = client.get(
        "/api/v1/analytics/diet",
        params={"days": 7, "end": DAY},
        headers=auth_headers,
    ).json()
    assert diet["total_calories"] == 600
    assert diet["total_protein"] == 30

    water = client.get(
        "/api/v1/analytics/water",
        params={"days": 7, "end": DAY},
        headers=auth_headers,
    ).json()
    assert water["total_ml"] == 1500
    assert water["total_glasses"] == 6


def test_weight_progress(client, auth_headers):
    client.post(
        "/api/v1/weights",
        json={"weight": 80.0, "date": "2026-04-01"},
        headers=auth_headers,
    )
    client.post(
        "/api/v1/weights",
        json={"weight": 78.0, "date": "2026-04-10"},
        headers=auth_headers,
    )
    resp = client.get(
        "/api/v1/analytics/weight-progress",
        params={"days": 0},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["start_weight"] == 80.0
    assert data["latest_weight"] == 78.0
    assert data["change"] == -2.0
    assert len(data["series"]) == 2


def test_dashboard_overview(client, auth_headers):
    _seed(client, auth_headers)
    # An active goal drives progress metrics.
    client.post(
        "/api/v1/goals",
        json={"target_weight": 70, "target_workouts_per_week": 2, "status": "active"},
        headers=auth_headers,
    )
    resp = client.get(
        "/api/v1/dashboard/overview", params={"day": DAY}, headers=auth_headers
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["calories_burned_today"] == 300
    assert data["calories_consumed_today"] == 600
    assert data["water_ml_today"] == 1500
    assert data["current_weight"] == 75.0
    assert data["target_weight"] == 70
    assert data["remaining_weight"] == 5.0
    assert data["workout_count_today"] == 1
    assert data["has_active_goal"] is True
    assert 0 <= data["daily_activity_score"] <= 100
    assert 0 <= data["goal_completion_percent"] <= 100
