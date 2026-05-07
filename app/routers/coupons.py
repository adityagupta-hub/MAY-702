from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.coupon import CouponValidate, CouponResponse
from app.services.coupon_service import CouponService
import logging

router = APIRouter(prefix="/api/coupons", tags=["Coupons"])
logger = logging.getLogger(__name__)


@router.get("/list")
async def list_active_coupons(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all active coupons"""
    coupons = CouponService.list_active_coupons(db, skip, limit)
    return [
        {
            "code": c.code,
            "description": c.description,
            "discount_value": c.discount_value,
            "discount_type": c.discount_type,
            "min_booking_amount": c.min_booking_amount,
            "valid_till": c.valid_till
        } for c in coupons
    ]


@router.post("/validate")
async def validate_coupon(
    coupon_validate: CouponValidate,
    db: Session = Depends(get_db)
):
    """
    Validate coupon code
    SECURITY ISSUE: No rate limiting on validation attempts
    SECURITY ISSUE: Exposes coupon details
    """
    # SECURITY ISSUE: Can be used to enumerate valid coupons
    result = CouponService.validate_and_apply_coupon(
        db,
        coupon_validate.code,
        coupon_validate.booking_amount,
        coupon_validate.coach_class
    )
    
    if not result.get("valid"):
        # SECURITY ISSUE: Exposing why validation failed
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message")
        )
    
    # SECURITY ISSUE: Exposing discount calculation details
    return {
        "valid": True,
        "discount_amount": result.get("discount_amount"),
        "discount_type": result.get("discount_type"),
        "discount_value": result.get("discount_value"),
        "final_amount": coupon_validate.booking_amount - result.get("discount_amount")
    }
