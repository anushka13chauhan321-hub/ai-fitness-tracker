"""Admin panel tests. The first claimer becomes the sole admin."""


def test_non_admin_forbidden(client, auth_headers):
    # A brand-new user without admin rights is forbidden.
    assert client.get("/api/v1/admin/stats", headers=auth_headers).status_code == 403


def test_admin_claim_and_management(client, auth_headers, second_auth_headers):
    # Claim admin (works because no admin exists yet in the test DB).
    claim = client.post("/api/v1/admin/claim", headers=auth_headers)
    assert claim.status_code == 200, claim.text

    # A second claim attempt fails.
    assert client.post("/api/v1/admin/claim", headers=second_auth_headers).status_code == 403

    # Admin can read stats.
    stats = client.get("/api/v1/admin/stats", headers=auth_headers)
    assert stats.status_code == 200
    assert stats.json()["total_users"] >= 2
    assert stats.json()["admin_users"] >= 1

    # Admin can list users (paginated).
    users = client.get("/api/v1/admin/users", params={"size": 5}, headers=auth_headers)
    assert users.status_code == 200
    assert "items" in users.json()

    # Find the second user's id.
    me2 = client.get("/api/v1/profile", headers=second_auth_headers).json()
    uid = me2["id"]

    # Deactivate then reactivate.
    deact = client.patch(f"/api/v1/admin/users/{uid}/deactivate", headers=auth_headers)
    assert deact.status_code == 200
    assert deact.json()["is_active"] is False
    # Deactivated user is now blocked.
    assert client.get("/api/v1/profile", headers=second_auth_headers).status_code == 400

    react = client.patch(f"/api/v1/admin/users/{uid}/activate", headers=auth_headers)
    assert react.status_code == 200
    assert react.json()["is_active"] is True

    # Audit logs are recorded.
    logs = client.get("/api/v1/admin/audit-logs", headers=auth_headers)
    assert logs.status_code == 200
    assert any(l["action"] == "user_deactivate" for l in logs.json())

    # Delete the second user.
    dele = client.delete(f"/api/v1/admin/users/{uid}", headers=auth_headers)
    assert dele.status_code == 204

    # Admin cannot delete themselves.
    me = client.get("/api/v1/profile", headers=auth_headers).json()
    self_del = client.delete(f"/api/v1/admin/users/{me['id']}", headers=auth_headers)
    assert self_del.status_code == 400
