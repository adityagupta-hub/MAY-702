from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PaymentInitiate(BaseModel):
    booking_id: int
    payment_method: str  # credit_card, debit_card, upi, netbanking, wallet


class PaymentCallback(BaseModel):
    transaction_id: str
    order_id: str
    status: str
    amount: float
    timestamp: str


class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: float
    payment_method: str
    payment_status: str
    gateway_transaction_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class RefundRequest(BaseModel):
    booking_id: int
    reason: str


class RefundResponse(BaseModel):
    refund_id: str
    booking_id: int
    refund_amount: float
    status: str
    estimated_time: str
