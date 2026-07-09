"""CRUD tests for diet, water, and weight endpoints."""


def test_diet_crud(client, auth_headers):
    payload = {
        "meal_type": "breakfast",
        "food_name": "Oatmeal",
        "calories": 300,
        "protein": 10,
        "carbohydrates": 50,
        "fats": 5,
        "meal_time": "08:30:00",
        "date": "2026-01-10",
    }
    created = client.post("/api/v1/diets", json=payload, headers=auth_headers)
    assert created.status_code == 201, created.text
    diet_id = created.json()["id"]

    # filter by meal_type
    listed = client.get(
        "/api/v1/diets",
        params={"meal_type": "breakfast"},
        headers=auth_headers,
    )
    assert any(d["id"] == diet_id for d in listed.json())

    # search by food_name
    searched = client.get(
        "/api/v1/diets", params={"search": "oat"}, headers=auth_headers
    )
    assert any(d["food_name"] == "Oatmeal" for d in searched.json())

    updated = client.put(
        f"/api/v1/diets/{diet_id}",
        json={"calories": 350},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["calories"] == 350

    deleted = client.delete(f"/api/v1/diets/{diet_id}", headers=auth_headers)
    assert deleted.status_code == 204


def test_water_crud(client, auth_headers):
    payload = {"glasses": 8, "quantity_ml": 2000, "date": "2026-01-10"}
    created = client.post("/api/v1/water", json=payload, headers=auth_headers)
    assert created.status_code == 201, created.text
    water_id = created.json()["id"]

    updated = client.put(
        f"/api/v1/water/{water_id}",
        json={"glasses": 10, "quantity_ml": 2500},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["glasses"] == 10

    deleted = client.delete(f"/api/v1/water/{water_id}", headers=auth_headers)
    assert deleted.status_code == 204


def test_weight_crud(client, auth_headers):
    payload = {
        "weight": 72.5,
        "body_fat_percentage": 18.0,
        "date": "2026-01-10",
    }
    created = client.post("/api/v1/weights", json=payload, headers=auth_headers)
    assert created.status_code == 201, created.text
    entry_id = created.json()["id"]

    updated = client.put(
        f"/api/v1/weights/{entry_id}",
        json={"weight": 71.0},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["weight"] == 71.0

    deleted = client.delete(
        f"/api/v1/weights/{entry_id}", headers=auth_headers
    )
    assert deleted.status_code == 204


def test_weight_validation(client, auth_headers):
    # body fat > 100 should be rejected
    resp = client.post(
        "/api/v1/weights",
        json={"weight": 70, "body_fat_percentage": 150, "date": "2026-01-10"},
        headers=auth_headers,
    )
    assert resp.status_code == 422
