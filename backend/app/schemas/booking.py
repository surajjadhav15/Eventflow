from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookingCreate(BaseModel):
    event_id: int = Field(gt=0)
    ticket_count: int = Field(ge=1)


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    ticket_count: int
    total_price: Decimal
    booked_at: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)
