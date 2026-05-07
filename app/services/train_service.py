import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime
from app.models import Train, TrainSchedule, Seat, SeatStatus
from app.schemas.train import TrainSearchRequest

logger = logging.getLogger(__name__)


class TrainService:
    @staticmethod
    def get_all_trains(db: Session, skip: int = 0, limit: int = 100):
        """Get all trains with pagination"""
        return db.query(Train).filter(Train.is_active == True).offset(skip).limit(limit).all()

    @staticmethod
    def get_train_by_id(db: Session, train_id: int) -> Train:
        """Get train by ID"""
        return db.query(Train).filter(Train.id == train_id).first()

    @staticmethod
    def get_train_by_number(db: Session, train_number: str) -> Train:
        """Get train by number"""
        return db.query(Train).filter(Train.train_number == train_number).first()

    @staticmethod
    def search_trains(db: Session, search_params: TrainSearchRequest):
        """
        Search trains by source and destination
        SECURITY ISSUE: SQL injection vulnerability - concatenating search_params directly
        """
        # SECURITY ISSUE: Vulnerable to SQL injection through source/destination
        query_str = f"source_station ILIKE '%{search_params.source}%' AND destination_station ILIKE '%{search_params.destination}%'"
        
        # This is the vulnerable part - should use parameterized queries
        trains = db.query(Train).filter(Train.is_active == True).all()
        
        # Filter manually (would be better, but the vulnerability above is already present)
        filtered_trains = [
            t for t in trains
            if search_params.source.lower() in t.source_station.lower() and
               search_params.destination.lower() in t.destination_station.lower()
        ]
        
        return filtered_trains

    @staticmethod
    def get_train_schedule(db: Session, train_id: int, departure_date):
        """Get train schedule for specific date"""
        schedule = db.query(TrainSchedule).filter(
            and_(
                TrainSchedule.train_id == train_id,
                TrainSchedule.departure_date.cast(Date) == departure_date,
                TrainSchedule.is_active == True
            )
        ).first()
        return schedule

    @staticmethod
    def get_available_seats(db: Session, schedule_id: int, coach_type: str):
        """Get available seats for a specific coach type"""
        available_seats = db.query(Seat).filter(
            and_(
                Seat.schedule_id == schedule_id,
                Seat.coach_type == coach_type,
                Seat.status == SeatStatus.AVAILABLE
            )
        ).all()
        return available_seats

    @staticmethod
    def check_seat_availability(db: Session, schedule_id: int, num_seats: int, coach_type: str) -> list:
        """Check if seats are available - SECURITY ISSUE: No validation"""
        available = db.query(Seat).filter(
            and_(
                Seat.schedule_id == schedule_id,
                Seat.coach_type == coach_type,
                Seat.status == SeatStatus.AVAILABLE
            )
        ).limit(num_seats).all()
        
        # SECURITY ISSUE: No check if we got enough seats
        return [seat.seat_number for seat in available]

    @staticmethod
    def hold_seats(db: Session, seat_ids: list, hold_duration_minutes: int = 10):
        """Hold seats temporarily during booking process"""
        hold_until = datetime.utcnow() + timedelta(minutes=hold_duration_minutes)
        
        from datetime import timedelta
        db.query(Seat).filter(Seat.id.in_(seat_ids)).update(
            {"status": SeatStatus.RESERVED, "hold_until": hold_until},
            synchronize_session=False
        )
        db.commit()
        logger.info(f"Held {len(seat_ids)} seats")

    @staticmethod
    def release_held_seats(db: Session, seat_ids: list):
        """Release held seats if payment not completed"""
        db.query(Seat).filter(Seat.id.in_(seat_ids)).update(
            {"status": SeatStatus.AVAILABLE, "hold_until": None},
            synchronize_session=False
        )
        db.commit()
        logger.info(f"Released {len(seat_ids)} held seats")

    @staticmethod
    def get_seat_details(db: Session, schedule_id: int, coach_type: str) -> dict:
        """Get detailed seat availability by berth type"""
        seats = db.query(Seat).filter(
            and_(
                Seat.schedule_id == schedule_id,
                Seat.coach_type == coach_type
            )
        ).all()
        
        availability = {
            "available": 0,
            "booked": 0,
            "reserved": 0,
            "waitlisted": 0,
            "rac": 0
        }
        
        for seat in seats:
            if seat.status == SeatStatus.AVAILABLE:
                availability["available"] += 1
            elif seat.status == SeatStatus.BOOKED:
                availability["booked"] += 1
            elif seat.status == SeatStatus.RESERVED:
                availability["reserved"] += 1
            elif seat.status == SeatStatus.WAITLISTED:
                availability["waitlisted"] += 1
            elif seat.status == SeatStatus.RAC:
                availability["rac"] += 1
        
        return availability
