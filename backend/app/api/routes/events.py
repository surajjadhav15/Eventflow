
from datetime import datetime, timezone
from datetime import date, datetime, time, timezone
from decimal import Decimal
from fastapi import Query
from app.schemas.event import EventCreate, EventResponse

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_admin_user, get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"],
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    if payload.start_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Event date must be in the future",
        )

    existing_event = db.scalar(
        select(Event).where(Event.event_code == payload.event_code)
    )

    if existing_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        )

    event = Event(**payload.model_dump())

    db.add(event)

    try:
        db.commit()
        db.refresh(event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        )

    return event

@router.get("", response_model=list[EventResponse])
def list_events(
    category: str | None = None,
    name: str | None = None,
    venue: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Event)

    if category:
        query = query.where(Event.category.ilike(category))

    if name:
        query = query.where(Event.name.ilike(f"%{name}%"))

    if venue:
        query = query.where(Event.venue.ilike(f"%{venue}%"))

    if start_date:
        query = query.where(
            Event.start_at >= datetime.combine(
                start_date, time.min, tzinfo=timezone.utc
            )
        )

    if end_date:
        query = query.where(
            Event.start_at <= datetime.combine(
                end_date, time.max, tzinfo=timezone.utc
            )
        )

    if min_price is not None:
        query = query.where(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.where(Event.ticket_price <= max_price)

    return db.scalars(
        query.order_by(Event.start_at.asc())
    ).all()

@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    event = db.get(Event, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    allowed_fields = {
        "name",
        "venue",
        "category",
        "start_at",
        "ticket_price",
        "seats_available",
    }

    updates = {
        key: value
        for key, value in payload.items()
        if key in allowed_fields
    }

    if "start_at" in updates and updates["start_at"] <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=422,
            detail="Event date must be in the future",
        )

    for key, value in updates.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user),
):
    event = db.get(Event, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    db.delete(event)
    db.commit()

