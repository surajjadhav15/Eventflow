
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_protected_endpoint_accepts_valid_token():
    email = f"protected-{uuid4().hex}@example.com"
    password = "StrongPass123!"

    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == email


def test_protected_endpoint_rejects_missing_token():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_protected_endpoint_rejects_invalid_token():
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
