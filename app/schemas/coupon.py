from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CouponValidate(BaseModel):
    code: str
    booking_amount: float
    coach_class: Optional[str] = None
    route: Optional[str] = None


class CouponResponse(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    max_discount_amount: Optional[float]
    is_valid: bool
    applicable_amount: float


class CouponListResponse(BaseModel):
    code: str
    description: str
    discount_value: float
    discount_type: str
    valid_till: datetime

    class Config:
        from_attributes = True
