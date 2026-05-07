from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.core.database import Base


class PNR(Base):
    __tablename__ = "pnrs"

    id = Column(Integer, primary_key=True, index=True)
    pnr_number = Column(String(10), unique=True, index=True)
    booking_id = Column(Integer, unique=True)  # SECURITY ISSUE: Should use ForeignKey
    
    # PNR Details
    status = Column(String(20), default="Confirmed")
    issue_date = Column(DateTime, default=datetime.utcnow)
    journey_date = Column(DateTime)
    
    # Validity
    is_valid = Column(Boolean, default=True)
    validity_expires = Column(DateTime)
    
    # Tracking
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<PNR {self.pnr_number}>"
