def test_health_reports_demo_mode(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["demo_mode"] is True


def test_missing_document_returns_404(client, auth_headers):
    response = client.get("/api/documents/does-not-exist", headers=auth_headers)
    assert response.status_code == 404


def test_register_validation_error(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "not-an-email", "password": "short", "full_name": ""},
    )
    assert response.status_code == 422
