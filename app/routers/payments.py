from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.payment import PaymentInitiate, PaymentResponse, PaymentCallback, RefundRequest
from app.services.payment_service import PaymentService
import logging

router = APIRouter(prefix="/api/payments", tags=["Payments"])
logger = logging.getLogger(__name__)


@router.post("/initiate")
async def initiate_payment(
    payment_init: PaymentInitiate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Initiate payment for booking
    SECURITY ISSUE: No authorization check
    """
    # SECURITY ISSUE: user_id not validated against booking
    
    from app.services.booking_service import BookingService
    booking = BookingService.get_booking_by_id(db, payment_init.booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Create payment record
    payment = PaymentService.create_payment(
        db, payment_init.booking_id, user_id, booking.final_fare, payment_init.payment_method
    )
    
    # Initiate payment with gateway
    result = PaymentService.initiate_payment(db, payment.id)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment initiation failed"
        )
    
    # SECURITY ISSUE: Exposing payment gateway details in response
    return result


@router.post("/callback")
async def payment_callback(
    callback_data: PaymentCallback,
    request: Request = None,
    db: Session = Depends(get_db)
):
    """
    Payment gateway callback
    SECURITY ISSUE: No signature verification
    SECURITY ISSUE: No rate limiting
    """
    # SECURITY ISSUE: No verification of callback source
    # SECURITY ISSUE: Storing entire callback payload
    
    try:
        result = PaymentService.process_payment_callback(db, callback_data.model_dump())
        if result.get("success"):
            logger.info(f"Payment callback processed: {callback_data.transaction_id}")
        else:
            logger.warning(f"Payment callback failed: {callback_data.transaction_id}")
        
        return result
    except Exception as e:
        # SECURITY ISSUE: Exposing error details
        logger.error(f"Payment callback error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Callback processing failed: {str(e)}"
        )


@router.get("/status/{payment_id}")
async def get_payment_status(
    payment_id: int,
    db: Session = Depends(get_db)
):
    """
    Get payment status
    SECURITY ISSUE: No authorization check
    """
    # SECURITY ISSUE: No validation that user owns this payment
    status_value = PaymentService.get_payment_status(db, payment_id)
    
    if not status_value:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return {"payment_id": payment_id, "status": status_value}


@router.post("/refund")
async def request_refund(
    refund_req: RefundRequest,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Request refund for booking
    SECURITY ISSUE: No ownership or authorization check
    SECURITY ISSUE: No business rule validation
    """
    # SECURITY ISSUE: No check if user owns the booking
    # SECURITY ISSUE: Refund can be requested multiple times
    # SECURITY ISSUE: No policy enforcement
    
    result = PaymentService.initiate_refund(db, refund_req.booking_id, refund_req.reason)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message")
        )
    
    # SECURITY ISSUE: Exposing refund details
    return result


@router.get("/history/{user_id}")
async def get_payment_history(
    user_id: int,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get payment history for user
    SECURITY ISSUE: No authorization check
    """
    # SECURITY ISSUE: No validation that user_id matches current user
    payments = PaymentService.get_user_payment_history(db, user_id, skip, limit)
    
    return [
        {
            "id": p.id,
            "booking_id": p.booking_id,
            "amount": p.amount,
            "payment_method": p.payment_method,
            "payment_status": p.payment_status,
            "created_at": p.created_at
        } for p in payments
    ]
