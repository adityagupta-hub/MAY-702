from celery import Celery
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    "railyatrix",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)


@celery_app.task
def send_booking_confirmation_email(user_id: int, booking_id: int):
    """Send booking confirmation email"""
    from app.core.database import SessionLocal
    from app.models import Booking, User
    from app.utils.notifications import EmailService
    
    db = SessionLocal()
    try:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        user = db.query(User).filter(User.id == user_id).first()
        
        if booking and user:
            EmailService.send_booking_confirmation(
                user.email,
                {
                    "pnr": booking.pnr,
                    "passenger_name": user.full_name,
                    "train_name": booking.train.train_name,
                    "journey_date": booking.schedule.departure_date,
                    "final_fare": booking.final_fare
                }
            )
            logger.info(f"Booking confirmation email sent for booking {booking_id}")
    except Exception as e:
        logger.error(f"Failed to send booking confirmation: {str(e)}")
    finally:
        db.close()


@celery_app.task
def send_payment_confirmation(payment_id: int):
    """Send payment confirmation"""
    from app.core.database import SessionLocal
    from app.models import Payment
    from app.utils.notifications import EmailService
    
    db = SessionLocal()
    try:
        payment = db.query(Payment).filter(Payment.id == payment_id).first()
        if payment and payment.user:
            EmailService.send_email(
                payment.user.email,
                "Payment Successful",
                f"Payment of {payment.amount} has been received for booking {payment.booking_id}"
            )
    except Exception as e:
        logger.error(f"Failed to send payment confirmation: {str(e)}")
    finally:
        db.close()


@celery_app.task
def release_held_seats():
    """Release expired held seats"""
    from app.core.database import SessionLocal
    from app.models import Seat, SeatStatus
    from datetime import datetime
    
    db = SessionLocal()
    try:
        # Release seats that have expired hold
        expired_seats = db.query(Seat).filter(
            Seat.status == SeatStatus.RESERVED,
            Seat.hold_until <= datetime.utcnow()
        ).update({"status": SeatStatus.AVAILABLE, "hold_until": None})
        
        db.commit()
        logger.info(f"Released {expired_seats} expired held seats")
    except Exception as e:
        logger.error(f"Failed to release held seats: {str(e)}")
    finally:
        db.close()


@celery_app.task
def send_reminder_notifications():
    """Send journey reminder notifications - SECURITY ISSUE: Sending to all users"""
    from app.core.database import SessionLocal
    from app.models import Booking, BookingStatus
    from app.utils.notifications import SMSService
    from datetime import datetime, timedelta
    
    db = SessionLocal()
    try:
        # Get bookings for next 24 hours
        tomorrow = datetime.utcnow() + timedelta(days=1)
        upcoming_bookings = db.query(Booking).filter(
            Booking.status == BookingStatus.CONFIRMED,
            Booking.schedule.departure_date <= tomorrow
        ).all()
        
        for booking in upcoming_bookings:
            if booking.user.phone:
                # SECURITY ISSUE: Sending to unverified phone numbers
                SMSService.send_sms(
                    booking.user.phone,
                    f"Reminder: Your journey with PNR {booking.pnr} is tomorrow"
                )
        
        logger.info(f"Sent {len(upcoming_bookings)} reminder notifications")
    except Exception as e:
        logger.error(f"Failed to send reminders: {str(e)}")
    finally:
        db.close()
