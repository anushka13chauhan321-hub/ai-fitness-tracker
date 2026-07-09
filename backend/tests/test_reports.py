"""Report generation tests (PDF / CSV / Excel)."""

DAY = "2026-06-01"


def _seed(client, headers):
    client.post("/api/v1/workouts", json={
        "exercise_name": "Run", "category": "cardio", "calories_burned": 250,
        "duration_minutes": 30, "workout_date": DAY}, headers=headers)
    client.post("/api/v1/weights", json={"weight": 77.0, "date": DAY}, headers=headers)


def test_reports_require_auth(client):
    assert client.get("/api/v1/reports/weekly").status_code == 401


def test_pdf_report(client, auth_headers):
    _seed(client, auth_headers)
    r = client.get("/api/v1/reports/weekly", params={"format": "pdf"}, headers=auth_headers)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == "application/pdf"
    assert r.content[:4] == b"%PDF"


def test_csv_report(client, auth_headers):
    _seed(client, auth_headers)
    r = client.get("/api/v1/reports/monthly", params={"format": "csv"}, headers=auth_headers)
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    assert b"Report" in r.content


def test_excel_report(client, auth_headers):
    _seed(client, auth_headers)
    r = client.get("/api/v1/reports/yearly", params={"format": "excel"}, headers=auth_headers)
    assert r.status_code == 200
    # XLSX files are ZIP archives -> start with "PK".
    assert r.content[:2] == b"PK"


def test_invalid_period(client, auth_headers):
    r = client.get("/api/v1/reports/decade", params={"format": "pdf"}, headers=auth_headers)
    assert r.status_code == 422
