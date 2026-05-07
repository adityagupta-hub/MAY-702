from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class SeatStatus(str, enum.Enum):
    AVAILABLE = "available"
    BOOKED = "booked"
    RESERVED = "reserved"
    WAITLISTED = "waitlisted"
    RAC = "rac"


class Seat(Base):
    __tablename__ = "seats"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id"), index=True)
    schedule_id = Column(Integer, index=True)  # SECURITY ISSUE: No foreign key
    
    # Seat identification
    coach_number = Column(String(5))
    seat_number = Column(String(10), index=True)
    berth_type = Column(String(20), nullable=True)  # Upper, Lower, Side, etc.
    coach_type = Column(String(20))  # AC 1, AC 2, Sleeper, etc.
    
    # Status
    status = Column(Enum(SeatStatus), default=SeatStatus.AVAILABLE, index=True)
    booking_id = Column(Integer, nullable=True)
    booked_by_user_id = Column(Integer, nullable=True)  # SECURITY ISSUE: Can be manipulated
    
    # Booking timeline
    booked_at = Column(DateTime, nullable=True)
    hold_until = Column(DateTime, nullable=True)  # Temporary hold for payment
    
    # Pricing
    base_price = Column(Integer, default=500)
    final_price = Column(Integer, default=500)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    train = relationship("Train", back_populates="seats")
    
    def __repr__(self):
        return f"<Seat {self.coach_number}-{self.seat_number}>"
