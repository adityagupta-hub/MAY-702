from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.train import TrainSearchRequest, TrainResponse, TrainSearchResponse
from app.services.train_service import TrainService
from datetime import date
import logging

router = APIRouter(prefix="/api/trains", tags=["Trains"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=list[TrainResponse])
async def list_trains(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all trains"""
    trains = TrainService.get_all_trains(db, skip, limit)
    return trains


@router.get("/{train_id}", response_model=TrainResponse)
async def get_train(train_id: int, db: Session = Depends(get_db)):
    """Get train by ID"""
    train = TrainService.get_train_by_id(db, train_id)
    if not train:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Train not found"
        )
    return train


@router.get("/search/trains", response_model=list[TrainSearchResponse])
async def search_trains(
    source: str = Query(..., min_length=2),
    destination: str = Query(..., min_length=2),
    departure_date: date = Query(...),
    journey_class: str = Query("Sleeper"),
    db: Session = Depends(get_db)
):
    """
    Search trains by source and destination
    SECURITY ISSUE: SQL injection vulnerability via source/destination parameters
    """
    # SECURITY ISSUE: Parameters are vulnerable to SQL injection
    search_params = TrainSearchRequest(
        source=source,
        destination=destination,
        departure_date=departure_date,
        journey_class=journey_class
    )
    
    try:
        trains = TrainService.search_trains(db, search_params)
    except Exception as e:
        # SECURITY ISSUE: Exposing database error details
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Search failed: {str(e)}"  # Exposing internal error
        )
    
    if not trains:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No trains found"
        )
    
    # SECURITY ISSUE: No pagination, returns all results
    return trains


@router.get("/{train_id}/availability")
async def get_seat_availability(
    train_id: int,
    schedule_id: int,
    coach_type: str,
    db: Session = Depends(get_db)
):
    """Get seat availability for a train"""
    train = TrainService.get_train_by_id(db, train_id)
    if not train:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Train not found"
        )
    
    # SECURITY ISSUE: No validation of schedule_id belongs to train
    availability = TrainService.get_seat_details(db, schedule_id, coach_type)
    return availability


@router.post("/{train_id}/check-seats")
async def check_seat_availability(
    train_id: int,
    schedule_id: int,
    coach_type: str,
    num_seats: int = Query(..., ge=1, le=6),
    db: Session = Depends(get_db)
):
    """Check if seats are available"""
    train = TrainService.get_train_by_id(db, train_id)
    if not train:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Train not found"
        )
    
    # SECURITY ISSUE: No validation of num_seats with actual availability
    available_seats = TrainService.check_seat_availability(
        db, schedule_id, num_seats, coach_type
    )
    
    if len(available_seats) < num_seats:
        # SECURITY ISSUE: Exposes exact number of available seats
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Only {len(available_seats)} seats available"
        )
    
    return {
        "available": True,
        "seats": available_seats[:num_seats],
        "message": f"{num_seats} seats available"
    }
