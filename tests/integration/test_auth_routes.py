from fastapi.testclient import TestClient

def test_register_and_login_flow(client: TestClient):
    """Verify registration and login endpoints."""
    r = client.post("/api/auth/register", json={"email": "test@example.com", "password": "secret"})
    assert r.status_code in (201, 409)
    l = client.post("/api/auth/login", json={"email": "test@example.com", "password": "secret"})
    assert l.status_code == 201
    data = l.json()
    assert "access_token" in data
