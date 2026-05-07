from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PNRCheck(BaseModel):
    pnr: str


class PNRResponse(BaseModel):
    pnr_number: str
    train_number: str
    train_name: str
    journey_date: datetime
    source_station: str
    destination_station: str
    status: str
    booking_status: str
    passengers: list
    total_fare: float
    is_valid: bool
    validity_expires: Optional[datetime]

    class Config:
        from_attributes = True


class PNRDetailResponse(PNRResponse):
    seats_allotted: list
    coach_number: str
    coach_type: str
    platform_number: Optional[str]
    current_location: Optional[str]
    train_status: str
