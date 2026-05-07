from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean
from datetime import datetime
from app.core.database import Base


class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True)
    description = Column(String(255))
    
    # Discount details - SECURITY ISSUE: Can be manipulated to grant excessive discounts
    discount_type = Column(String(10))  # "percentage" or "fixed"
    discount_value = Column(Float)
    max_discount_amount = Column(Float, nullable=True)
    min_booking_amount = Column(Float, default=0)
    
    # Validity
    valid_from = Column(DateTime)
    valid_till = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Usage limits
    usage_limit = Column(Integer, nullable=True)
    times_used = Column(Integer, default=0)
    max_per_user = Column(Integer, default=1)
    
    # Conditions
    applicable_routes = Column(String(255), nullable=True)  # Comma-separated
    applicable_classes = Column(String(255), nullable=True)  # Comma-separated
    exclude_weekends = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Coupon {self.code}>"
