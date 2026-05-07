from sqlalchemy import Column, Integer, String, DateTime, Float, Enum, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(str, enum.Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    NETBANKING = "netbanking"
    WALLET = "wallet"


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), index=True, unique=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    # Payment details - SECURITY ISSUE: Card details stored in plain text
    amount = Column(Float)
    payment_method = Column(Enum(PaymentMethod))
    card_last_four = Column(String(4), nullable=True)  # Still should not be stored
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, index=True)
    
    # Gateway response - SECURITY ISSUE: Storing sensitive gateway responses
    gateway_transaction_id = Column(String(100), nullable=True)
    gateway_order_id = Column(String(100), nullable=True)
    gateway_response = Column(Text, nullable=True)  # Storing entire response with sensitive data
    
    # Refund information
    refund_initiated_at = Column(DateTime, nullable=True)
    refund_completed_at = Column(DateTime, nullable=True)
    refund_amount = Column(Float, nullable=True)
    refund_gateway_id = Column(String(100), nullable=True)
    
    # Callback validation - SECURITY ISSUE: Insecure callback validation
    callback_received = Column(String(500), nullable=True)  # Storing callback payload
    callback_validated = Column(String(10), default="no")  # Manual validation check
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="payments")
    booking = relationship("Booking", back_populates="payment")
    
    def __repr__(self):
        return f"<Payment {self.id} - {self.payment_status}>"
