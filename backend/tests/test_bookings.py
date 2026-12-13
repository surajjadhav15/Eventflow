from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.main import app
from app.models.user import User
from app.models.event import Event


client = TestClient(app)


def create_user_token():
    email = f"user-{uuid4().hex}@example.com"
    password = "StrongPass123!"

    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200

    return login.json()["access_token"]


def create_test_event():
    email = f"admin-{uuid4().hex}@example.com"
    password = "StrongPass123!"

    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )

    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.email == email))
        admin.role = "admin"
        db.commit()

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    token = login.json()["access_token"]

    event = {
        "event_code": f"BOOK-{uuid4().hex[:10]}",
        "name": "Booking Test Event",
        "venue": "Mumbai",
        "category": "Technology",
        "start_at": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "seats_available": 10,
    }

    response = client.post(
        "/api/v1/events",
        json=event,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201

    return response.json()


def test_user_can_book_tickets():
    token = create_user_token()
    event = create_test_event()

    response = client.post(
        "/api/v1/bookings",
        json={"event_id": event["id"], "ticket_count": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["ticket_count"] == 2
    assert float(response.json()["total_price"]) == 1000.0
    assert response.json()["status"] == "confirmed"

    with SessionLocal() as db:
        updated_event = db.get(Event, event["id"])
        assert updated_event.seats_available == 8

def test_user_can_view_own_bookings():
    token = create_user_token()
    event = create_test_event()

    headers = {"Authorization": f"Bearer {token}"}

    booking = client.post(
        "/api/v1/bookings",
        json={"event_id": event["id"], "ticket_count": 2},
        headers=headers,
    )
    assert booking.status_code == 201

    response = client.get("/api/v1/bookings", headers=headers)

    assert response.status_code == 200
    assert any(
        item["id"] == booking.json()["id"]
        for item in response.json()
    )


def test_user_can_cancel_own_booking():
    token = create_user_token()
    event = create_test_event()

    headers = {"Authorization": f"Bearer {token}"}

    booking = client.post(
        "/api/v1/bookings",
        json={"event_id": event["id"], "ticket_count": 2},
        headers=headers,
    )
    assert booking.status_code == 201

    response = client.post(
        f"/api/v1/bookings/{booking.json()['id']}/cancel",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    with SessionLocal() as db:
        updated_event = db.get(Event, event["id"])
        assert updated_event.seats_available == 10
