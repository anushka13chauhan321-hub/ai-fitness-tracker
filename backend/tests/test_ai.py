"""AI assistant endpoint tests."""

DAY = "2026-05-10"


def _seed(client, headers):
    client.post("/api/v1/workouts", json={
        "exercise_name": "Run", "category": "cardio", "calories_burned": 300,
        "duration_minutes": 40, "workout_date": DAY}, headers=headers)
    client.post("/api/v1/diets", json={
        "meal_type": "lunch", "food_name": "Bowl", "calories": 600, "protein": 30,
        "carbohydrates": 70, "fats": 20, "date": DAY}, headers=headers)
    client.post("/api/v1/water", json={
        "glasses": 6, "quantity_ml": 1500, "date": DAY}, headers=headers)
    client.post("/api/v1/weights", json={"weight": 80.0, "date": DAY}, headers=headers)


def test_ai_requires_auth(client):
    for path in ["/ai/workout", "/ai/diet", "/ai/tips", "/ai/recommendations"]:
        assert client.get(f"/api/v1{path}").status_code == 401


def test_ai_workout(client, auth_headers):
    _seed(client, auth_headers)
    r = client.get("/api/v1/ai/workout", params={"day": DAY}, headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["focus"]
    assert body["duration_minutes"] > 0
    assert isinstance(body["suggested_exercises"], list)
    assert body["rationale"]


def test_ai_diet_uses_profile(client, auth_headers):
    # Complete the profile so BMR-based diet is produced.
    client.put("/api/v1/profile", json={
        "height_cm": 180, "age": 28, "gender": "male", "activity_level": "moderate"
    }, headers=auth_headers)
    _seed(client, auth_headers)
    r = client.get("/api/v1/ai/diet", params={"day": DAY}, headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["recommended_calories"] > 1000
    assert body["protein_g"] > 0
    assert body["water_ml"] > 0
    assert len(body["sample_meals"]) >= 3


def test_ai_tips(client, auth_headers):
    _seed(client, auth_headers)
    r = client.get("/api/v1/ai/tips", params={"day": DAY}, headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert "daily_tips" in body and "weekly_tips" in body


def test_ai_full_recommendations(client, auth_headers):
    client.put("/api/v1/profile", json={
        "height_cm": 175, "age": 30, "gender": "male", "activity_level": "active"
    }, headers=auth_headers)
    _seed(client, auth_headers)
    client.post("/api/v1/goals", json={
        "target_weight": 75, "target_workouts_per_week": 4, "status": "active"
    }, headers=auth_headers)
    r = client.get("/api/v1/ai/recommendations", params={"day": DAY}, headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["profile_complete"] is True
    assert body["bmi"] is not None
    assert body["bmr"] is not None
    assert body["workout"]["focus"]
    assert body["diet"]["recommended_calories"] > 0
    assert body["calorie_recommendation"] > 0
    assert body["water_recommendation_ml"] > 0
    assert isinstance(body["goal_suggestions"], list) and body["goal_suggestions"]
