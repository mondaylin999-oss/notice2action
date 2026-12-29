def test_register_and_login(client):
    register = client.post(
        "/api/auth/register",
        json={"email": "aung@example.com", "password": "Password123", "full_name": "Aung Min"},
    )
    assert register.status_code == 201
    assert "access_token" in register.json()

    login = client.post("/api/auth/login", json={"email": "aung@example.com", "password": "Password123"})
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "aung@example.com"


def test_login_rejects_invalid_password(client):
    client.post(
        "/api/auth/register",
        json={"email": "aung@example.com", "password": "Password123", "full_name": "Aung Min"},
    )
    response = client.post("/api/auth/login", json={"email": "aung@example.com", "password": "wrong-password"})
    assert response.status_code == 401


def test_me_requires_auth(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
