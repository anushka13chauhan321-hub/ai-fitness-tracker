"""Dashboard summary aggregation tests."""

DAY = "2026-02-15"


def test_dashboard_summary_aggregates(client, auth_headers):
    # Two workouts on DAY -> calories burned should sum.
    client.post(
        "/api/v1/workouts",
        json={
            "exercise_name": "Run",
            "category": "cardio",
            "calories_burned": 300,
            "workout_date": DAY,
        },
        headers=auth_headers,
    )
    client.post(
        "/api/v1/workouts",
        json={
            "exercise_name": "Cycle",
            "category": "cardio",
            "calories_burned": 150,
            "workout_date": DAY,
        },
        headers=auth_headers,
    )

    # Diet consumed
    client.post(
        "/api/v1/diets",
        json={
            "meal_type": "lunch",
            "food_name": "Rice Bowl",
            "calories": 600,
            "date": DAY,
        },
        headers=auth_headers,
    )

    # Water
    client.post(
        "/api/v1/water",
        json={"glasses": 6, "quantity_ml": 1500, "date": DAY},
        headers=auth_headers,
    )

    # Weight
    client.post(
        "/api/v1/weights",
        json={"weight": 70.0, "date": DAY},
        headers=auth_headers,
    )

    resp = client.get(
        "/api/v1/dashboard/summary",
        params={"day": DAY},
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["calories_burned"] == 450.0
    assert data["calories_consumed"] == 600.0
    assert data["water_glasses"] == 6
    assert data["water_ml"] == 1500
    assert data["current_weight"] == 70.0


def test_dashboard_defaults_to_today(client, auth_headers):
    resp = client.get("/api/v1/dashboard/summary", headers=auth_headers)
    assert resp.status_code == 200
    # No data for today for a fresh user -> zeros.
    data = resp.json()
    assert data["calories_burned"] == 0.0
    assert data["calories_consumed"] == 0.0
