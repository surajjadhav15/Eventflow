
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_regular_user_cannot_access_admin_endpoint():
    email = f"user-{uuid4().hex}@example.com"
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
        "/api/v1/admin/test",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
