from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.pnr import PNRCheck, PNRResponse
from app.services.booking_service import BookingService
import logging

router = APIRouter(prefix="/api/pnr", tags=["PNR Tracking"])
logger = logging.getLogger(__name__)


@router.post("/check")
async def check_pnr_status(
    pnr_check: PNRCheck,
    db: Session = Depends(get_db)
):
    """
    Check PNR status
    SECURITY ISSUE: No authentication required
    SECURITY ISSUE: Exposes passenger PII
    """
    # SECURITY ISSUE: No authentication - anyone can check any PNR
    booking = BookingService.get_booking_by_pnr(db, pnr_check.pnr)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PNR not found"
        )
    
    # SECURITY ISSUE: Exposing all passenger details
    passengers_info = [
        {
            "name": p.name,
            "age": p.age,
            "aadhar": p.aadhar_number,  # SECURITY ISSUE: Exposing unencrypted Aadhar
            "seat": p.seat_number,
            "status": "Confirmed" if booking.status == "confirmed" else "Pending"
        } for p in booking.passengers
    ]
    
    # SECURITY ISSUE: Exposing sensitive booking details
    return {
        "pnr_number": booking.pnr,
        "train_number": booking.train.train_number,
        "train_name": booking.train.train_name,
        "source_station": booking.train.source_station,
        "destination_station": booking.train.destination_station,
        "journey_date": booking.schedule.departure_date,
        "status": booking.status,
        "passengers": passengers_info,
        "total_fare": booking.final_fare,
        "booked_by": booking.user.email,  # SECURITY ISSUE: Exposing user email
        "booking_date": booking.created_at
    }


@router.get("/{pnr}")
async def get_pnr_details(pnr: str, db: Session = Depends(get_db)):
    """
    Get PNR details
    SECURITY ISSUE: No authentication
    """
    # SECURITY ISSUE: Exposes all booking details without authentication
    booking = BookingService.get_booking_by_pnr(db, pnr)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PNR not found"
        )
    
    return {
        "pnr": booking.pnr,
        "train_number": booking.train.train_number,
        "status": booking.status,
        "passengers": [p.name for p in booking.passengers],
        "final_fare": booking.final_fare
    }
