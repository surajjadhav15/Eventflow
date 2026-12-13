from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse


router = APIRouter(
    prefix="/api/v1/bookings",
    tags=["Bookings"],
)


@router.post(
    "",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.scalar(
        select(Event)
        .where(Event.id == payload.event_id)
        .with_for_update()
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    if event.start_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Cannot book a past event",
        )

    if payload.ticket_count > event.seats_available:
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available",
        )

    total_price = event.ticket_price * payload.ticket_count

    event.seats_available -= payload.ticket_count

    booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        ticket_count=payload.ticket_count,
        total_price=total_price,
        status="confirmed",
    )

    db.add(booking)

    try:
        db.commit()
        db.refresh(booking)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Booking could not be completed",
        )

    return booking

@router.get("", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookings = db.scalars(
        select(Booking)
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.booked_at.desc())
    ).all()

    return bookings


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == current_user.id,
        )
        .with_for_update()
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found",
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking already cancelled",
        )

    event = db.scalar(
        select(Event)
        .where(Event.id == booking.event_id)
        .with_for_update()
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    if event.start_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel booking after event starts",
        )

    event.seats_available += booking.ticket_count
    booking.status = "cancelled"

    db.commit()
    db.refresh(booking)

    return booking
