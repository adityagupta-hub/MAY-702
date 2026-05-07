from sqlalchemy import Column, Integer, String, DateTime, Float, Enum, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    WAITLISTED = "waitlisted"
    RAC = "rac"  # Reservation Against Cancellation


class BookingType(str, enum.Enum):
    INSTANT = "instant"
    ADVANCE = "advance"
    TATKAL = "tatkal"


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    pnr = Column(String(10), unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    train_id = Column(Integer, ForeignKey("trains.id"), index=True)
    schedule_id = Column(Integer, ForeignKey("train_schedules.id"), index=True)
    
    # Booking details
    booking_type = Column(Enum(BookingType), default=BookingType.INSTANT)
    coach_type = Column(String(20))  # AC 1, AC 2, Sleeper, etc.
    seats_booked = Column(String(100))  # Comma-separated seat numbers - SECURITY ISSUE: Vulnerable to SQL injection
    num_passengers = Column(Integer)
    total_fare = Column(Float)
    discount_applied = Column(Float, default=0.0)
    final_fare = Column(Float)
    
    # Payment and status
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING, index=True)
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=True)
    
    # Cancellation tracking (SECURITY ISSUE: Sensitive data in logs)
    cancelled_at = Column(DateTime, nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    refund_amount = Column(Float, nullable=True)
    refund_processed = Column(Boolean, default=False)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    booked_till = Column(DateTime, nullable=True)  # Time until which booking is confirmed
    
    # Metadata - SECURITY ISSUE: IP addresses stored
    user_ip_address = Column(String(50), nullable=True)
    booking_device = Column(String(100), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    train = relationship("Train", back_populates="bookings")
    schedule = relationship("TrainSchedule", back_populates="bookings")
    passengers = relationship("Passenger", back_populates="booking", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="booking")
    notifications = relationship("Notification", back_populates="booking", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Booking PNR: {self.pnr}>"
