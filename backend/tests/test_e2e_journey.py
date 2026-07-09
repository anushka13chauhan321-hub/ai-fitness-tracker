"""End-to-end journey exercising auth, tracking, AI, reports, and security
in a single realistic sequence."""
import uuid
from datetime import date


def test_full_user_journey(client):
    today = date.today().isoformat()
    email = f"e2e_{uuid.uuid4().hex[:8]}@example.com"

    # 1. Register
    reg = client.post(
        "/api/v1/auth/register",
        json={"full_name": "E2E User", "email": email, "password": "password123"},
    )
    assert reg.status_code == 201, reg.text
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # 2. Complete the profile (needed for BMI/BMR-driven AI)
    prof = client.put(
        "/api/v1/profile",
        json={"height_cm": 178, "age": 29, "gender": "male", "activity_level": "moderate"},
        headers=headers,
    )
    assert prof.status_code == 200

    # 3. Log activity across all trackers
    assert client.post("/api/v1/workouts", json={
        "exercise_name": "Run", "category": "cardio", "calories_burned": 350,
        "duration_minutes": 40, "workout_date": today}, headers=headers).status_code == 201
    assert client.post("/api/v1/diets", json={
        "meal_type": "lunch", "food_name": "Bowl", "calories": 650, "protein": 35,
        "carbohydrates": 70, "fats": 20, "date": today}, headers=headers).status_code == 201
    assert client.post("/api/v1/water", json={
        "glasses": 8, "quantity_ml": 2000, "date": today}, headers=headers).status_code == 201
    assert client.post("/api/v1/weights", json={
        "weight": 82.0, "date": today}, headers=headers).status_code == 201

    # 4. Dashboard reflects the logged data
    ov = client.get("/api/v1/dashboard/overview", headers=headers)
    assert ov.status_code == 200
    assert ov.json()["calories_burned_today"] == 350
    assert ov.json()["water_ml_today"] == 2000

    # 5. Set a goal
    assert client.post("/api/v1/goals", json={
        "target_weight": 78, "target_workouts_per_week": 4, "status": "active"
    }, headers=headers).status_code == 201

    # 6. AI recommendations use the computed BMI/BMR
    ai = client.get("/api/v1/ai/recommendations", headers=headers)
    assert ai.status_code == 200
    assert ai.json()["profile_complete"] is True
    assert ai.json()["bmi"] is not None and ai.json()["bmr"] is not None

    # 7. Reports in every format
    pdf = client.get("/api/v1/reports/weekly", params={"format": "pdf"}, headers=headers)
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    xls = client.get("/api/v1/reports/monthly", params={"format": "excel"}, headers=headers)
    assert xls.status_code == 200 and xls.content[:2] == b"PK"
    csv = client.get("/api/v1/reports/yearly", params={"format": "csv"}, headers=headers)
    assert csv.status_code == 200

    # 8. Reminders
    assert client.post("/api/v1/reminders", json={
        "type": "water", "time": "09:00"}, headers=headers).status_code == 201

    # 9. Refresh-token flow
    pair = client.post("/api/v1/auth/refresh-token", headers=headers)
    assert pair.status_code == 200
    refreshed = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": pair.json()["refresh_token"]}
    )
    assert refreshed.status_code == 200

    # 10. Change password, then log in with the new one
    assert client.post("/api/v1/profile/change-password", json={
        "current_password": "password123", "new_password": "newpassword456"
    }, headers=headers).status_code == 200
    relogin = client.post("/api/v1/auth/login", data={
        "username": email, "password": "newpassword456"})
    assert relogin.status_code == 200
