import logging
import json
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Fake email service for notifications"""
    
    @staticmethod
    def send_email(to_email: str, subject: str, body: str) -> bool:
        """Send email"""
        # SECURITY ISSUE: Credentials in config
        try:
            logger.info(f"[FAKE EMAIL] To: {to_email}, Subject: {subject}")
            logger.debug(f"[FAKE EMAIL] Body: {body}")  # SECURITY ISSUE: Logging email content
            return True
        except Exception as e:
            logger.error(f"Email sending failed: {str(e)}")
            return False
    
    @staticmethod
    def send_booking_confirmation(email: str, booking_data: dict) -> bool:
        """Send booking confirmation email"""
        subject = f"Booking Confirmation - PNR {booking_data.get('pnr')}"
        body = f"""
        Dear {booking_data.get('passenger_name')},
        
        Your booking has been confirmed!
        
        PNR: {booking_data.get('pnr')}
        Train: {booking_data.get('train_name')}
        Date: {booking_data.get('journey_date')}
        
        Amount: {booking_data.get('final_fare')}
        """
        
        return EmailService.send_email(email, subject, body)


class SMSService:
    """Fake SMS service for notifications"""
    
    @staticmethod
    def send_sms(phone: str, message: str) -> bool:
        """Send SMS"""
        try:
            logger.info(f"[FAKE SMS] To: {phone}, Message: {message}")
            return True
        except Exception as e:
            logger.error(f"SMS sending failed: {str(e)}")
            return False
    
    @staticmethod
    def send_booking_confirmation_sms(phone: str, pnr: str, train_name: str) -> bool:
        """Send booking confirmation SMS"""
        message = f"RailYatriX: Your booking is confirmed! PNR: {pnr}, Train: {train_name}"
        return SMSService.send_sms(phone, message)


class NotificationService:
    """Unified notification service"""
    
    @staticmethod
    def send_notification(notification_type: str, user_data: dict, channel: str = "email"):
        """Send notification through specified channel"""
        if channel == "email":
            return EmailService.send_email(
                user_data.get("email"),
                notification_type,
                json.dumps(user_data)
            )
        elif channel == "sms":
            return SMSService.send_sms(
                user_data.get("phone"),
                notification_type
            )
        
        return False
