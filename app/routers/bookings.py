from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.booking import BookingCreate, BookingResponse, BookingCancellation, BookingDetailResponse
from app.services.booking_service import BookingService
from app.services.payment_service import PaymentService
import logging

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreate,
    user_id: int = Query(...),
    request: Request = None,
    db: Session = Depends(get_db)
):
    """
    Create a new booking
    SECURITY ISSUE: No authentication check, user_id from query parameter
    """
    try:
        # SECURITY ISSUE: user_id from query - can be any user
        # SECURITY ISSUE: No authorization check
        booking = BookingService.create_booking(
            db, user_id, booking_data, ip_address=request.client.host if request else None
        )
        
        # Add passengers
        for idx, passenger in enumerate(booking_data.passengers):
            seats = booking.seats_booked.split(",") if booking.seats_booked else []
            seat_num = seats[idx] if idx < len(seats) else f"TBD_{idx}"
            BookingService.add_passenger_to_booking(db, booking.id, passenger, seat_num)
        
        return booking
    except Exception as e:
        # SECURITY ISSUE: Exposing error details
        logger.error(f"Booking creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Booking failed: {str(e)}"
        )


@router.get("/{booking_id}", response_model=BookingDetailResponse)
async def get_booking(
    booking_id: int,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """
    Get booking details
    SECURITY ISSUE: IDOR - no validation that user owns the booking
    """
    booking = BookingService.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # SECURITY ISSUE: No check if user_id matches booking.user_id
    # Any user can access any booking
    
    return booking


@router.get("/pnr/{pnr}")
async def get_booking_by_pnr(pnr: str, db: Session = Depends(get_db)):
    """
    Get booking by PNR
    SECURITY ISSUE: No authentication - exposes booking details
    """
    booking = BookingService.get_booking_by_pnr(db, pnr)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # SECURITY ISSUE: Exposes all booking details without authentication
    return {
        "pnr": booking.pnr,
        "train_number": booking.train.train_number,
        "status": booking.status,
        "passengers": [
            {
                "name": p.name,
                "age": p.age,
                "aadhar_number": p.aadhar_number  # SECURITY ISSUE: Exposing PII
            } for p in booking.passengers
        ],
        "final_fare": booking.final_fare,
        "user_email": booking.user.email  # SECURITY ISSUE: Exposing user email
    }


@router.get("/user/{user_id}/bookings")
async def get_user_bookings(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get user's bookings
    SECURITY ISSUE: No authorization check
    """
    bookings = BookingService.get_user_bookings(db, user_id, skip, limit)
    return bookings


@router.post("/{booking_id}/cancel")
async def cancel_booking(
    booking_id: int,
    cancellation: BookingCancellation,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """
    Cancel a booking
    SECURITY ISSUE: No ownership validation
    """
    # SECURITY ISSUE: No check if user owns the booking
    result = BookingService.cancel_booking(db, booking_id, cancellation.reason)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message")
        )
    
    # SECURITY ISSUE: Sensitive cancellation data exposed in response
    return result


@router.post("/{booking_id}/apply-coupon")
async def apply_coupon_to_booking(
    booking_id: int,
    coupon_code: str,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """
    Apply coupon to booking
    SECURITY ISSUE: No rate limiting, IDOR vulnerability
    """
    # SECURITY ISSUE: No validation of coupon code - vulnerable to manipulation
    # SECURITY ISSUE: No check if user owns booking
    
    result = BookingService.apply_coupon(db, booking_id, coupon_code)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message")
        )
    
    return result
