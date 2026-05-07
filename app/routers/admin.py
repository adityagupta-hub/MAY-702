from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
import logging
import csv
import io
from datetime import datetime

router = APIRouter(prefix="/api/admin", tags=["Admin"])
logger = logging.getLogger(__name__)


@router.get("/stats")
async def get_admin_stats(db: Session = Depends(get_db)):
    """
    Get admin dashboard statistics
    SECURITY ISSUE: No role-based access control
    """
    from app.models import User, Booking, Payment, Train, BookingStatus, PaymentStatus
    
    # SECURITY ISSUE: No admin role check
    total_users = db.query(User).count()
    total_bookings = db.query(Booking).count()
    pending_payments = db.query(Payment).filter(
        Payment.payment_status == PaymentStatus.PENDING
    ).count()
    active_trains = db.query(Train).filter(Train.is_active == True).count()
    
    # Calculate revenue
    successful_payments = db.query(Payment).filter(
        Payment.payment_status == PaymentStatus.SUCCESS
    ).all()
    total_revenue = sum(p.amount for p in successful_payments)
    
    # Today's bookings
    from sqlalchemy import func
    today = datetime.utcnow().date()
    today_bookings = db.query(func.count(Booking.id)).filter(
        func.cast(Booking.created_at, Date) == today
    ).scalar()
    
    return {
        "total_users": total_users,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
        "active_trains": active_trains,
        "pending_payments": pending_payments,
        "today_bookings": today_bookings or 0,
        "month_revenue": total_revenue  # Simplified
    }


@router.get("/users")
async def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    List all users
    SECURITY ISSUE: No role-based access control
    SECURITY ISSUE: Exposes user PII
    """
    from app.models import User
    
    # SECURITY ISSUE: No admin role validation
    users = db.query(User).offset(skip).limit(limit).all()
    
    # SECURITY ISSUE: Exposing sensitive user information
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "phone": u.phone,
            "aadhar": u.aadhar_number,  # SECURITY ISSUE: Exposing unencrypted Aadhar
            "pan": u.pan_number,  # SECURITY ISSUE: Exposing unencrypted PAN
            "is_verified": u.is_verified,
            "created_at": u.created_at
        } for u in users
    ]


@router.get("/bookings")
async def list_all_bookings(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    List all bookings
    SECURITY ISSUE: No access control
    """
    from app.models import Booking
    
    # SECURITY ISSUE: No role check
    query = db.query(Booking)
    if status:
        query = query.filter(Booking.status == status)
    
    bookings = query.offset(skip).limit(limit).all()
    
    # SECURITY ISSUE: Exposing all booking details
    return [
        {
            "id": b.id,
            "pnr": b.pnr,
            "user_id": b.user_id,
            "status": b.status,
            "final_fare": b.final_fare,
            "created_at": b.created_at
        } for b in bookings
    ]


@router.post("/reports/export")
async def export_report(
    report_type: str,  # bookings, revenue, users
    start_date: str = None,
    end_date: str = None,
    format: str = "csv",
    db: Session = Depends(get_db)
):
    """
    Export reports
    SECURITY ISSUE: No access control
    SECURITY ISSUE: Command injection vulnerability in report generation
    """
    from app.models import Booking, Payment, User
    import subprocess
    
    # SECURITY ISSUE: No validation of report_type
    # SECURITY ISSUE: Command injection vulnerability
    if report_type == "bookings":
        # SECURITY ISSUE: Using unsanitized input in shell command
        output_file = f"/tmp/bookings_report_{report_type}_{start_date}.csv"
        # VULNERABLE: Command injection
        cmd = f"echo 'Exporting {report_type} from {start_date} to {end_date}' >> {output_file}"
        
        try:
            subprocess.run(cmd, shell=True, check=True)  # DANGEROUS: shell=True
        except subprocess.CalledProcessError as e:
            logger.error(f"Report generation failed: {str(e)}")
            # SECURITY ISSUE: Exposing error details
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Report generation failed: {str(e)}"
            )
        
        # SECURITY ISSUE: Exposing file path
        return {
            "report_id": report_type,
            "status": "generated",
            "file_path": output_file,
            "format": format
        }
    
    return {"message": "Report generation started"}


@router.post("/{user_id}/disable")
async def disable_user(
    user_id: int,
    reason: str = None,
    db: Session = Depends(get_db)
):
    """
    Disable user account
    SECURITY ISSUE: No role-based access control
    """
    from app.models import User
    
    # SECURITY ISSUE: No admin role check
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = False
    db.commit()
    
    logger.warning(f"User disabled: {user.username}, Reason: {reason}")
    
    return {"message": "User disabled successfully"}


@router.get("/trains/performance")
async def get_train_performance(
    train_id: int = None,
    db: Session = Depends(get_db)
):
    """
    Get train performance metrics
    SECURITY ISSUE: No access control
    """
    from app.models import Train, Booking, BookingStatus
    
    # SECURITY ISSUE: No role validation
    if train_id:
        bookings = db.query(Booking).filter(Booking.train_id == train_id).all()
    else:
        bookings = db.query(Booking).all()
    
    confirmed = len([b for b in bookings if b.status == BookingStatus.CONFIRMED])
    cancelled = len([b for b in bookings if b.status == BookingStatus.CANCELLED])
    
    return {
        "total_bookings": len(bookings),
        "confirmed_bookings": confirmed,
        "cancelled_bookings": cancelled,
        "occupancy_rate": (confirmed / len(bookings) * 100) if bookings else 0
    }


@router.post("/send-notification")
async def send_admin_notification(
    user_id: int,
    message: str,
    notification_type: str = "promotional",
    db: Session = Depends(get_db)
):
    """
    Send notification to user (admin broadcast)
    SECURITY ISSUE: No access control
    SECURITY ISSUE: No input validation
    """
    from app.models import Notification, NotificationType, NotificationChannel
    
    # SECURITY ISSUE: No admin role check
    # SECURITY ISSUE: No input sanitization
    
    notification = Notification(
        user_id=user_id,
        notification_type=notification_type,
        channel=NotificationChannel.EMAIL,
        subject="Admin Notification",
        message=message,
        is_sent=True
    )
    
    db.add(notification)
    db.commit()
    
    logger.info(f"Admin notification sent to user {user_id}: {message}")
    
    return {"message": "Notification sent"}
