from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PassengerBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    age: int = Field(..., ge=1, le=120)
    gender: str
    aadhar_number: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None


class PassengerCreate(PassengerBase):
    is_pwd: bool = False
    is_senior_citizen: bool = False
    requires_assistance: bool = False


class PassengerUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    is_pwd: Optional[bool] = None
    is_senior_citizen: Optional[bool] = None
    requires_assistance: Optional[bool] = None


class PassengerResponse(PassengerBase):
    id: int
    booking_id: int
    seat_number: str
    checked_in: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PassengerDetailResponse(PassengerResponse):
    berth_type: Optional[str]
    is_pwd: bool
    is_senior_citizen: bool
    requires_assistance: bool
    checked_in_at: Optional[datetime]
