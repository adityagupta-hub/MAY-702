from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Passenger(Base):
    __tablename__ = "passengers"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), index=True)
    
    # Personal Details
    name = Column(String(100), index=True)
    age = Column(Integer)
    gender = Column(String(10))
    aadhar_number = Column(String(12), nullable=True)  # SECURITY ISSUE: No encryption
    phone_number = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    
    # Seat allocation
    seat_number = Column(String(10), index=True)
    berth_type = Column(String(20), nullable=True)  # Upper, Lower, Side, etc.
    
    # Health & Requirements
    is_pwd = Column(Boolean, default=False)
    is_senior_citizen = Column(Boolean, default=False)
    requires_assistance = Column(Boolean, default=False)
    
    # Check-in status
    checked_in = Column(Boolean, default=False)
    checked_in_at = Column(DateTime, nullable=True)
    
    # Metadata - SECURITY ISSUE: Storing unnecessary PII
    id_proof_type = Column(String(20), nullable=True)
    id_proof_number = Column(String(50), nullable=True)  # No encryption
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    booking = relationship("Booking", back_populates="passengers")
    
    def __repr__(self):
        return f"<Passenger {self.name} - {self.seat_number}>"
