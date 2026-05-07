import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime
from app.models import Coupon

logger = logging.getLogger(__name__)


class CouponService:
    @staticmethod
    def get_coupon_by_code(db: Session, code: str) -> Coupon:
        """Get coupon by code"""
        return db.query(Coupon).filter(Coupon.code == code).first()

    @staticmethod
    def validate_and_apply_coupon(db: Session, code: str, booking_amount: float, coach_class: str = None) -> dict:
        """
        Validate and apply coupon
        SECURITY ISSUE: No rate limiting on coupon validation
        """
        coupon = CouponService.get_coupon_by_code(db, code)
        
        if not coupon:
            logger.warning(f"Invalid coupon code: {code}")
            return {"valid": False, "message": "Invalid coupon code"}
        
        if not coupon.is_active:
            return {"valid": False, "message": "Coupon is inactive"}
        
        # Check validity dates
        now = datetime.utcnow()
        if now < coupon.valid_from or now > coupon.valid_till:
            return {"valid": False, "message": "Coupon expired"}
        
        # Check minimum booking amount
        if booking_amount < coupon.min_booking_amount:
            return {"valid": False, "message": f"Minimum booking amount: {coupon.min_booking_amount}"}
        
        # SECURITY ISSUE: No check for usage limit per user
        # SECURITY ISSUE: Coupon usage tracking is not secure
        
        # Calculate discount
        if coupon.discount_type == "percentage":
            discount_amount = booking_amount * (coupon.discount_value / 100)
        else:  # fixed
            discount_amount = coupon.discount_value
        
        # Cap discount
        if coupon.max_discount_amount:
            discount_amount = min(discount_amount, coupon.max_discount_amount)
        
        # SECURITY ISSUE: Usage limit not enforced
        coupon.times_used += 1
        db.commit()
        
        logger.info(f"Coupon applied: {code}, Discount: {discount_amount}")
        
        return {
            "valid": True,
            "discount_amount": discount_amount,
            "discount_type": coupon.discount_type,
            "discount_value": coupon.discount_value
        }

    @staticmethod
    def list_active_coupons(db: Session, skip: int = 0, limit: int = 20):
        """Get list of active coupons"""
        now = datetime.utcnow()
        return db.query(Coupon).filter(
            and_(
                Coupon.is_active == True,
                Coupon.valid_from <= now,
                Coupon.valid_till >= now
            )
        ).offset(skip).limit(limit).all()
