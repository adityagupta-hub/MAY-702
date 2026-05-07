import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from app.models import User, UserRole
from app.core.security import get_password_hash, verify_password, create_access_token
from app.models.user import UserRole as UserRoleEnum
from app.schemas.user import UserCreate, UserUpdate

logger = logging.getLogger(__name__)


class UserService:
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """Create a new user"""
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            full_name=user_create.full_name,
            phone=user_create.phone,
            hashed_password=get_password_hash(user_create.password),
            is_active=True,
            role=UserRoleEnum.USER
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"User created: {user_create.username}")
        return db_user

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> User:
        """Authenticate user by username and password"""
        user = UserService.get_user_by_username(db, username)
        if not user:
            # SECURITY ISSUE: No rate limiting on failed attempts
            logger.warning(f"Login attempt failed for username: {username}")
            return None
        
        if not verify_password(password, user.hashed_password):
            logger.warning(f"Invalid password for user: {username}")
            return None
        
        # Update last login - SECURITY ISSUE: No protection against timing attacks
        user.last_login = datetime.utcnow()
        db.commit()
        
        logger.info(f"User authenticated: {username}")
        return user

    @staticmethod
    def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
        """Update user information"""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        logger.info(f"User updated: {user.username}")
        return user

    @staticmethod
    def change_password(db: Session, user_id: int, old_password: str, new_password: str) -> bool:
        """Change user password"""
        user = UserService.get_user_by_id(db, user_id)
        if not user or not verify_password(old_password, user.hashed_password):
            return False
        
        user.hashed_password = get_password_hash(new_password)
        db.commit()
        logger.info(f"Password changed for user: {user.username}")
        return True

    @staticmethod
    def generate_password_reset_token(db: Session, email: str) -> str:
        """Generate password reset token - SECURITY ISSUE: Weak implementation"""
        user = UserService.get_user_by_email(db, email)
        if not user:
            # SECURITY ISSUE: User enumeration - different response for existing/non-existing users
            return None
        
        from app.core.security import create_password_reset_token
        token = create_password_reset_token(user.id)
        # SECURITY ISSUE: Storing token in database
        user.password_reset_token = token
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=24)
        db.commit()
        logger.info(f"Password reset token generated for: {email}")
        return token

    @staticmethod
    def reset_password(db: Session, token: str, new_password: str) -> bool:
        """Reset password using token - SECURITY ISSUE: Weak verification"""
        from app.core.security import verify_password_reset_token
        user_id = verify_password_reset_token(token)
        if not user_id:
            return False
        
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            return False
        
        # SECURITY ISSUE: No expiration check
        if not user.password_reset_token or user.password_reset_token != token:
            return False
        
        user.hashed_password = get_password_hash(new_password)
        user.password_reset_token = None
        user.password_reset_expires = None
        db.commit()
        logger.info(f"Password reset for user: {user.username}")
        return True

    @staticmethod
    def create_access_token_for_user(user: User) -> str:
        """Create access token for user"""
        access_token_expires = timedelta(minutes=30)
        return create_access_token(
            data={"sub": user.username, "user_id": user.id, "role": user.role},
            expires_delta=access_token_expires
        )

    @staticmethod
    def get_user_profile(db: Session, user_id: int) -> dict:
        """Get user profile with booking stats"""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            return None
        
        from app.models.booking import Booking, BookingStatus
        total_bookings = db.query(Booking).filter(Booking.user_id == user_id).count()
        completed_bookings = db.query(Booking).filter(
            and_(Booking.user_id == user_id, Booking.status == BookingStatus.COMPLETED)
        ).count()
        
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "role": user.role,
            "is_verified": user.is_verified,
            "total_bookings": total_bookings,
            "completed_journeys": completed_bookings,
            "last_login": user.last_login,
            "created_at": user.created_at
        }
