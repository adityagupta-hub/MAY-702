from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class BookingBase(BaseModel):
    train_id: int
    schedule_id: int
    coach_type: str
    num_passengers: int = Field(..., ge=1, le=6)


class BookingCreate(BookingBase):
    passengers: List[dict]
    coupon_code: Optional[str] = None


class BookingSeatRequest(BaseModel):
    coach_type: str
    num_seats: int = Field(..., ge=1, le=6)


class BookingResponse(BaseModel):
    id: int
    pnr: str
    train_id: int
    user_id: int
    status: str
    coach_type: str
    num_passengers: int
    total_fare: float
    discount_applied: float
    final_fare: float
    created_at: datetime
    booked_till: Optional[datetime]

    class Config:
        from_attributes = True


class BookingDetailResponse(BookingResponse):
    seats_booked: str
    booking_type: str
    payment_id: Optional[int]
    passengers: List[dict]


class BookingCancellation(BaseModel):
    booking_id: int
    reason: Optional[str] = None


class BookingCancellationResponse(BaseModel):
    booking_id: int
    status: str
    refund_amount: float
    message: str


class BookingListResponse(BaseModel):
    id: int
    pnr: str
    train_name: str
    source_station: str
    destination_station: str
    departure_date: datetime
    status: str
    final_fare: float
    created_at: datetime

    class Config:
        from_attributes = True
