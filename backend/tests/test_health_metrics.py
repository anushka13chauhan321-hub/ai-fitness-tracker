"""BMI / BMR endpoint tests."""


def test_metrics_require_auth(client):
    resp = client.post(
        "/api/v1/metrics/calculate",
        json={"weight": 70, "height": 175, "age": 30},
    )
    assert resp.status_code == 401


def test_bmi_bmr_calculation(client, auth_headers):
    resp = client.post(
        "/api/v1/metrics/calculate",
        json={
            "weight": 70,
            "height": 175,
            "age": 30,
            "gender": "male",
            "activity_level": "moderate",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    # BMI = 70 / 1.75^2 = 22.86 -> 22.9
    assert abs(data["bmi"] - 22.9) < 0.1
    assert data["bmi_category"] == "Normal weight"
    # Mifflin-St Jeor male: 10*70 + 6.25*175 - 5*30 + 5 = 1648.75 -> 1649
    assert abs(data["bmr"] - 1649) < 1
    # TDEE moderate = bmr * 1.55
    assert abs(data["recommended_calories"] - round(1648.75 * 1.55)) < 2
    # Water ~ 35 ml/kg
    assert data["recommended_water_ml"] == 2450
    assert data["healthy_weight_min"] > 0


def test_bmi_categories(client, auth_headers):
    # Underweight
    resp = client.post(
        "/api/v1/metrics/calculate",
        json={"weight": 45, "height": 175, "age": 25, "gender": "female"},
        headers=auth_headers,
    )
    assert resp.json()["bmi_category"] == "Underweight"


def test_metrics_validation(client, auth_headers):
    resp = client.post(
        "/api/v1/metrics/calculate",
        json={"weight": -5, "height": 175, "age": 30},
        headers=auth_headers,
    )
    assert resp.status_code == 422
