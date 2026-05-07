import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime
from app.models import Payment, PaymentStatus, Booking, BookingStatus

logger = logging.getLogger(__name__)


class PaymentService:
    @staticmethod
    def create_payment(db: Session, booking_id: int, user_id: int, amount: float, payment_method: str) -> Payment:
        """Create a payment record"""
        payment = Payment(
            booking_id=booking_id,
            user_id=user_id,
            amount=amount,
            payment_method=payment_method,
            payment_status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        logger.info(f"Payment created for booking {booking_id}: {amount}")
        return payment

    @staticmethod
    def initiate_payment(db: Session, payment_id: int) -> dict:
        """Initiate payment with fake gateway"""
        payment = db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment:
            return {"success": False, "message": "Payment not found"}
        
        # Fake payment gateway call
        gateway_order_id = f"ORDER_{payment_id}_{datetime.utcnow().timestamp()}"
        
        payment.gateway_order_id = gateway_order_id
        payment.payment_status = PaymentStatus.PROCESSING
        db.commit()
        
        logger.info(f"Payment initiated: {payment_id}, Order: {gateway_order_id}")
        
        return {
            "success": True,
            "payment_id": payment_id,
            "order_id": gateway_order_id,
            "amount": payment.amount,
            "redirect_url": f"https://fake-payment-gateway.com/pay?order_id={gateway_order_id}"
        }

    @staticmethod
    def process_payment_callback(db: Session, callback_data: dict) -> dict:
        """
        Process payment callback
        SECURITY ISSUE: Insecure callback validation - no signature verification
        """
        gateway_order_id = callback_data.get("order_id")
        transaction_id = callback_data.get("transaction_id")
        status = callback_data.get("status")
        
        payment = db.query(Payment).filter(
            Payment.gateway_order_id == gateway_order_id
        ).first()
        
        if not payment:
            logger.warning(f"Payment callback received for unknown order: {gateway_order_id}")
            return {"success": False, "message": "Payment not found"}
        
        # SECURITY ISSUE: No signature verification of callback
        # SECURITY ISSUE: Storing entire callback payload
        payment.callback_received = str(callback_data)
        payment.gateway_transaction_id = transaction_id
        
        if status == "success":
            payment.payment_status = PaymentStatus.SUCCESS
            payment.callback_validated = "yes"  # SECURITY ISSUE: Manual validation
            
            # Update booking status
            booking = db.query(Booking).filter(Booking.id == payment.booking_id).first()
            if booking:
                booking.status = BookingStatus.CONFIRMED
                booking.payment_id = payment.id
            
            logger.info(f"Payment successful: {payment_id}")
        else:
            payment.payment_status = PaymentStatus.FAILED
            logger.warning(f"Payment failed: {transaction_id}")
        
        db.commit()
        
        return {
            "success": True,
            "status": payment.payment_status,
            "message": "Callback processed"
        }

    @staticmethod
    def get_payment_status(db: Session, payment_id: int) -> str:
        """Get payment status"""
        payment = db.query(Payment).filter(Payment.id == payment_id).first()
        if payment:
            return payment.payment_status
        return None

    @staticmethod
    def initiate_refund(db: Session, booking_id: int, reason: str = None) -> dict:
        """Initiate refund for a booking"""
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return {"success": False, "message": "Booking not found"}
        
        payment = db.query(Payment).filter(Payment.id == booking.payment_id).first()
        if not payment:
            return {"success": False, "message": "No payment found for booking"}
        
        refund_amount = booking.refund_amount or booking.final_fare
        
        # SECURITY ISSUE: No verification of refund eligibility
        # SECURITY ISSUE: No security checks on who can request refund
        
        payment.payment_status = PaymentStatus.REFUNDED
        payment.refund_amount = refund_amount
        payment.refund_initiated_at = datetime.utcnow()
        payment.refund_gateway_id = f"REFUND_{payment_id}_{datetime.utcnow().timestamp()}"
        
        # Simulate refund processing
        payment.refund_completed_at = datetime.utcnow()
        booking.refund_processed = True
        
        db.commit()
        
        logger.info(f"Refund initiated for booking {booking_id}: {refund_amount}")
        
        return {
            "success": True,
            "refund_id": payment.refund_gateway_id,
            "refund_amount": refund_amount,
            "estimated_time": "3-5 business days"
        }

    @staticmethod
    def get_user_payment_history(db: Session, user_id: int, skip: int = 0, limit: int = 10):
        """Get payment history for a user"""
        return db.query(Payment).filter(
            Payment.user_id == user_id
        ).order_by(Payment.created_at.desc()).offset(skip).limit(limit).all()
