from sqlalchemy import Column, Integer, String, DateTime, Time, Float, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class TrainType(str, enum.Enum):
    EXPRESS = "express"
    SUPERFAST = "superfast"
    LOCAL = "local"
    INTERCITY = "intercity"
    RAJDHANI = "rajdhani"
    SHATABDI = "shatabdi"


class CoachType(str, enum.Enum):
    AC_1 = "AC 1"
    AC_2 = "AC 2"
    AC_3 = "AC 3"
    SLEEPER = "Sleeper"
    GENERAL = "General"
    FIRST_CLASS = "First Class"


class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), unique=True, index=True)
    train_name = Column(String(100), index=True)
    train_type = Column(Enum(TrainType), default=TrainType.EXPRESS)
    source_station = Column(String(50), index=True)
    destination_station = Column(String(50), index=True)
    
    # Coach information
    total_seats = Column(Integer, default=1000)
    ac_first_seats = Column(Integer, default=50)
    ac_second_seats = Column(Integer, default=100)
    ac_third_seats = Column(Integer, default=150)
    sleeper_seats = Column(Integer, default=300)
    general_seats = Column(Integer, default=400)
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    schedules = relationship("TrainSchedule", back_populates="train", cascade="all, delete-orphan")
    seats = relationship("Seat", back_populates="train", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="train", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Train {self.train_number} - {self.train_name}>"


class TrainSchedule(Base):
    __tablename__ = "train_schedules"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, index=True)  # SECURITY ISSUE: No foreign key constraint
    
    departure_date = Column(DateTime, index=True)
    arrival_date = Column(DateTime)
    departure_time = Column(Time)
    arrival_time = Column(Time)
    
    base_fare = Column(Float, default=500.0)
    ac_first_multiplier = Column(Float, default=5.0)
    ac_second_multiplier = Column(Float, default=3.0)
    ac_third_multiplier = Column(Float, default=2.0)
    sleeper_multiplier = Column(Float, default=1.5)
    general_multiplier = Column(Float, default=1.0)
    
    # Dynamic pricing (SECURITY ISSUE: Can be manipulated)
    surge_pricing_enabled = Column(Boolean, default=False)
    surge_multiplier = Column(Float, default=1.0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    train = relationship("Train", back_populates="schedules")
    bookings = relationship("Booking", back_populates="schedule")
    
    def __repr__(self):
        return f"<TrainSchedule {self.train_id} - {self.departure_date}>"
