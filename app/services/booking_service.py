import logging
import random
import string
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime, timedelta
from app.models import Booking, BookingStatus, Passenger, Seat, SeatStatus, PNR, Payment, PaymentStatus
from app.schemas.booking import BookingCreate

logger = logging.getLogger(__name__)


def generate_pnr() -> str:
    """Generate a random PNR"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))


class BookingService:
    @staticmethod
    def create_booking(db: Session, user_id: int, booking_data: BookingCreate, ip_address: str = None) -> Booking:
        """Create a new booking"""
        # SECURITY ISSUE: Direct object reference - no validation of schedule ownership
        # SECURITY ISSUE: No authorization check - any user can book any train
        
        pnr = generate_pnr()
        booking = Booking(
            pnr=pnr,
            user_id=user_id,
            train_id=booking_data.train_id,
            schedule_id=booking_data.schedule_id,
            coach_type=booking_data.coach_type,
            num_passengers=booking_data.num_passengers,
            status=BookingStatus.PENDING,
            user_ip_address=ip_address,  # SECURITY ISSUE: Storing IP
            booking_device="web",
            booked_till=datetime.utcnow() + timedelta(minutes=10)
        )
        
        db.add(booking)
        db.commit()
        db.refresh(booking)
        
        # Create PNR record
        pnr_record = PNR(
            pnr_number=pnr,
            booking_id=booking.id,
            journey_date=booking.schedule.departure_date
        )
        db.add(pnr_record)
        db.commit()
        
        logger.info(f"Booking created: PNR {pnr} for user {user_id}")
        return booking

    @staticmethod
    def add_passenger_to_booking(db: Session, booking_id: int, passenger_data: dict, seat_number: str):
        """Add passenger to booking"""
        passenger = Passenger(
            booking_id=booking_id,
            name=passenger_data.get("name"),
            age=passenger_data.get("age"),
            gender=passenger_data.get("gender"),
            aadhar_number=passenger_data.get("aadhar_number"),  # SECURITY ISSUE: Storing unencrypted
            phone_number=passenger_data.get("phone_number"),
            email=passenger_data.get("email"),
            seat_number=seat_number,
            is_pwd=passenger_data.get("is_pwd", False),
            is_senior_citizen=passenger_data.get("is_senior_citizen", False),
            requires_assistance=passenger_data.get("requires_assistance", False),
            id_proof_type=passenger_data.get("id_proof_type"),
            id_proof_number=passenger_data.get("id_proof_number")  # SECURITY ISSUE: No encryption
        )
        db.add(passenger)
        db.commit()
        db.refresh(passenger)
        return passenger

    @staticmethod
    def confirm_booking(db: Session, booking_id: int) -> bool:
        """Confirm booking after payment"""
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return False
        
        booking.status = BookingStatus.CONFIRMED
        booking.updated_at = datetime.utcnow()
        
        # Update seat status
        seat_numbers = booking.seats_booked.split(",")
        db.query(Seat).filter(
            Seat.seat_number.in_(seat_numbers)
        ).update({"status": SeatStatus.BOOKED}, synchronize_session=False)
        
        db.commit()
        logger.info(f"Booking confirmed: {booking.pnr}")
        return True

    @staticmethod
    def cancel_booking(db: Session, booking_id: int, reason: str = None) -> dict:
        """Cancel a booking"""
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return {"success": False, "message": "Booking not found"}
        
        if booking.status == BookingStatus.CANCELLED:
            return {"success": False, "message": "Booking already cancelled"}
        
        # Calculate refund - SECURITY ISSUE: No proper business logic, just returns full amount
        refund_amount = booking.final_fare
        if booking.status == BookingStatus.CONFIRMED:
            # SECURITY ISSUE: No policy enforcement
            refund_amount = booking.final_fare * 0.8  # 20% cancellation charge
        
        booking.status = BookingStatus.CANCELLED
        booking.cancelled_at = datetime.utcnow()
        booking.cancellation_reason = reason  # SECURITY ISSUE: Storing in logs
        booking.refund_amount = refund_amount
        booking.refund_processed = True
        
        # Release seats
        seat_numbers = booking.seats_booked.split(",") if booking.seats_booked else []
        if seat_numbers:
            db.query(Seat).filter(
                Seat.seat_number.in_(seat_numbers)
            ).update({"status": SeatStatus.AVAILABLE}, synchronize_session=False)
        
        db.commit()
        logger.info(f"Booking cancelled: {booking.pnr}, Refund: {refund_amount}")
        
        return {
            "success": True,
            "booking_id": booking_id,
            "refund_amount": refund_amount,
            "message": "Booking cancelled successfully"
        }

    @staticmethod
    def get_booking_by_pnr(db: Session, pnr: str) -> Booking:
        """Get booking by PNR"""
        return db.query(Booking).filter(Booking.pnr == pnr).first()

    @staticmethod
    def get_user_bookings(db: Session, user_id: int, skip: int = 0, limit: int = 10):
        """Get all bookings for a user"""
        return db.query(Booking).filter(
            Booking.user_id == user_id
        ).order_by(desc(Booking.created_at)).offset(skip).limit(limit).all()

    @staticmethod
    def get_booking_by_id(db: Session, booking_id: int) -> Booking:
        """Get booking by ID - SECURITY ISSUE: No ownership validation"""
        return db.query(Booking).filter(Booking.id == booking_id).first()

    @staticmethod
    def get_booking_status(db: Session, booking_id: int) -> str:
        """Get booking status"""
        booking = BookingService.get_booking_by_id(db, booking_id)
        if booking:
            return booking.status
        return None

    @staticmethod
    def apply_coupon(db: Session, booking_id: int, coupon_code: str) -> dict:
        """Apply coupon to booking"""
        from app.services.coupon_service import CouponService
        
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return {"success": False, "message": "Booking not found"}
        
        coupon_discount = CouponService.validate_and_apply_coupon(
            db, coupon_code, booking.final_fare, booking.coach_type
        )
        
        if not coupon_discount["valid"]:
            return {"success": False, "message": "Invalid coupon"}
        
        # SECURITY ISSUE: Coupon can be applied multiple times to same booking
        booking.discount_applied = coupon_discount["discount_amount"]
        booking.final_fare = booking.final_fare - coupon_discount["discount_amount"]
        db.commit()
        
        return {
            "success": True,
            "discount_amount": coupon_discount["discount_amount"],
            "final_fare": booking.final_fare
        }
