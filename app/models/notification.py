from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class NotificationType(str, enum.Enum):
    BOOKING_CONFIRMATION = "booking_confirmation"
    BOOKING_CANCELLED = "booking_cancelled"
    PAYMENT_SUCCESS = "payment_success"
    PAYMENT_FAILED = "payment_failed"
    TRAIN_DELAYED = "train_delayed"
    TRAIN_CANCELLED = "train_cancelled"
    SEAT_AVAILABLE = "seat_available"
    PROMOTIONAL = "promotional"
    REMINDER = "reminder"


class NotificationChannel(str, enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    IN_APP = "in_app"
    PUSH = "push"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)
    
    notification_type = Column(Enum(NotificationType))
    channel = Column(Enum(NotificationChannel), default=NotificationChannel.EMAIL)
    
    subject = Column(String(200))
    message = Column(Text)
    # SECURITY ISSUE: Storing recipient info can lead to enumeration attacks
    recipient_email = Column(String(100), nullable=True)
    recipient_phone = Column(String(20), nullable=True)
    
    # Status
    is_sent = Column(Boolean, default=False)
    sent_at = Column(DateTime, nullable=True)
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    
    # Retry information
    retry_count = Column(Integer, default=0)
    last_retry_at = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="notifications")
    booking = relationship("Booking", back_populates="notifications")
    
    def __repr__(self):
        return f"<Notification {self.notification_type}>"
