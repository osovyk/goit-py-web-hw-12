from fastapi.testclient import TestClient
from app.services.auth import generate_email_token

def register(client: TestClient, email: str, password: str) -> None:
    """Register a user for tests."""
    client.post("/api/auth/register", json={"email": email, "password": password})

def verify_account(client: TestClient, email: str) -> None:
    """Verify a user via token for tests."""
    token = generate_email_token(email, "verify")
    client.get(f"/api/auth/verify?token={token}")

def login_token(client: TestClient, email: str, password: str) -> str:
    """Return access token after login."""
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    return res.json()["access_token"]

def test_contacts_crud_verified_user(client: TestClient):
    """Ensure verified user can perform full CRUD on contacts."""
    email = "verified@example.com"
    password = "secret"
    register(client, email, password)
    verify_account(client, email)
    token = login_token(client, email, password)
    h = {"Authorization": f"Bearer {token}"}
    c = client.post("/api/contacts", headers=h, json={"first_name": "Ada", "last_name": "Lovelace", "email": "ada@ex.com", "phone": "123", "birthday": None, "extra": None})
    assert c.status_code == 201
    cid = c.json()["id"]
    g = client.get("/api/contacts", headers=h)
    assert g.status_code == 200 and any(i["id"] == cid for i in g.json())
    u = client.put(f"/api/contacts/{cid}", headers=h, json={"phone": "555"})
    assert u.status_code == 200 and u.json()["phone"] == "555"
    d = client.delete(f"/api/contacts/{cid}", headers=h)
    assert d.status_code == 204

def test_contacts_crud_unverified_user_forbidden(client: TestClient):
    """Ensure unverified user gets 403 for contacts operations."""
    email = "unverified@example.com"
    password = "secret"
    register(client, email, password)
    token = login_token(client, email, password)
    h = {"Authorization": f"Bearer {token}"}
    c = client.post("/api/contacts", headers=h, json={"first_name": "Ada", "last_name": "Lovelace", "email": "ada2@ex.com", "phone": "123", "birthday": None, "extra": None})
    assert c.status_code == 403
    g = client.get("/api/contacts", headers=h)
    assert g.status_code == 403
