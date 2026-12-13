
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.main import app
from app.models.user import User


client = TestClient(app)


def create_admin_token():
    email = f"admin-{uuid4().hex}@example.com"
    password = "StrongPass123!"

    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert register_response.status_code == 201

    with SessionLocal() as db:
        user = db.scalar(
            select(User).where(User.email == email)
        )
        user.role = "admin"
        db.commit()

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def test_admin_can_create_event():
    token = create_admin_token()

    event_data = {
        "event_code": f"EVT-{uuid4().hex[:10]}",
        "name": "Tech Conference 2027",
        "venue": "Mumbai Convention Centre",
        "category": "Technology",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 999.00,
        "seats_available": 200,
    }

    response = client.post(
        "/api/v1/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201

    data = response.json()
    assert data["event_code"] == event_data["event_code"]
    assert data["name"] == event_data["name"]
    assert data["seats_available"] == 200

def test_users_can_list_events():
    response = client.get("/api/v1/events")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_users_can_filter_events_by_category():
    token = create_admin_token()

    technology_code = f"TECH-{uuid4().hex[:10]}"
    music_code = f"MUSIC-{uuid4().hex[:10]}"

    base_event = {
        "name": "Test Category Event",
        "venue": "Mumbai",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "seats_available": 100,
    }

    for code, category in [
        (technology_code, "Technology"),
        (music_code, "Music"),
    ]:
        client.post(
            "/api/v1/events",
            json={
                **base_event,
                "event_code": code,
                "category": category,
            },
            headers={"Authorization": f"Bearer {token}"},
        )

    response = client.get(
        "/api/v1/events",
        params={"category": "Technology"},
    )

    assert response.status_code == 200

    results = response.json()
    result_codes = [event["event_code"] for event in results]

    assert technology_code in result_codes
    assert music_code not in result_codes

def test_users_can_search_events_by_name():
    token = create_admin_token()

    matching_code = f"SEARCH-{uuid4().hex[:10]}"
    other_code = f"OTHER-{uuid4().hex[:10]}"

    base_event = {
        "venue": "Mumbai",
        "category": "Technology",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "seats_available": 100,
    }

    for code, name in [
        (matching_code, "Python Developer Conference"),
        (other_code, "Music Festival"),
    ]:
        client.post(
            "/api/v1/events",
            json={
                **base_event,
                "event_code": code,
                "name": name,
            },
            headers={"Authorization": f"Bearer {token}"},
        )

    response = client.get(
        "/api/v1/events",
        params={"name": "Python"},
    )

    assert response.status_code == 200

    result_codes = [
        event["event_code"] for event in response.json()
    ]

    assert matching_code in result_codes
    assert other_code not in result_codes

def test_admin_can_update_event():
    token = create_admin_token()

    event_data = {
        "event_code": f"UPDATE-{uuid4().hex[:10]}",
        "name": "Original Event",
        "venue": "Mumbai",
        "category": "Technology",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "seats_available": 100,
    }

    create_response = client.post(
        "/api/v1/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/events/{event_id}",
        json={"name": "Updated Event"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Event"


def test_admin_can_delete_event():
    token = create_admin_token()

    event_data = {
        "event_code": f"DELETE-{uuid4().hex[:10]}",
        "name": "Event To Delete",
        "venue": "Mumbai",
        "category": "Technology",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "seats_available": 100,
    }

    create_response = client.post(
        "/api/v1/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/events/{event_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 204
