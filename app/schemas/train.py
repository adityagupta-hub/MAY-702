from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class TrainBase(BaseModel):
    train_number: str
    train_name: str
    train_type: str
    source_station: str
    destination_station: str


class TrainCreate(TrainBase):
    total_seats: int = 1000
    ac_first_seats: int = 50
    ac_second_seats: int = 100
    ac_third_seats: int = 150
    sleeper_seats: int = 300
    general_seats: int = 400


class TrainResponse(TrainBase):
    id: int
    total_seats: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TrainScheduleBase(BaseModel):
    train_id: int
    departure_date: datetime
    arrival_date: datetime
    base_fare: float = 500.0


class TrainScheduleCreate(TrainScheduleBase):
    pass


class TrainScheduleResponse(TrainScheduleBase):
    id: int
    ac_first_multiplier: float
    ac_second_multiplier: float
    ac_third_multiplier: float
    sleeper_multiplier: float
    general_multiplier: float

    class Config:
        from_attributes = True


class TrainSearchRequest(BaseModel):
    source: str
    destination: str
    departure_date: date
    journey_class: str = "Sleeper"
    adults: int = 1
    children: int = 0


class TrainSearchResponse(BaseModel):
    id: int
    train_number: str
    train_name: str
    source_station: str
    destination_station: str
    departure_time: str
    arrival_time: str
    journey_duration: str
    quota: str
    availability: dict
    min_fare: float
