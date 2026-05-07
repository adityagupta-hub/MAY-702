from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_token
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import UserService
from typing import Optional
import logging

router = APIRouter(prefix="/api/users", tags=["Users"])
logger = logging.getLogger(__name__)


def get_current_user(token: str, db: Session = Depends(get_db)):
    """Get current user from token"""
    # SECURITY ISSUE: Token extraction not from Authorization header
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    username = payload.get("sub")
    user = UserService.get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user


@router.get("/profile/{user_id}", response_model=dict)
async def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    """Get user profile - SECURITY ISSUE: No authorization check"""
    profile = UserService.get_user_profile(db, user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return profile


@router.put("/profile/{user_id}", response_model=UserResponse)
async def update_user_profile(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user profile - SECURITY ISSUE: No authorization check"""
    user = UserService.update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.post("/change-password")
async def change_password(
    user_id: int,
    old_password: str,
    new_password: str,
    db: Session = Depends(get_db)
):
    """Change user password - SECURITY ISSUE: No rate limiting"""
    success = UserService.change_password(db, user_id, old_password, new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )
    return {"message": "Password changed successfully"}


@router.post("/forgot-password")
async def forgot_password(email: str, db: Session = Depends(get_db)):
    """Request password reset - SECURITY ISSUE: User enumeration"""
    # SECURITY ISSUE: Exposes which emails are registered
    token = UserService.generate_password_reset_token(db, email)
    if not token:
        # SECURITY ISSUE: Exposing non-existence of email
        logger.info(f"Password reset requested for non-existent email: {email}")
        # Still return success to prevent enumeration
        pass
    
    # In real app, send email with reset link
    logger.info(f"Password reset token generated for: {email}")
    
    return {
        "message": "If email exists, password reset link has been sent",
        "token": token  # SECURITY ISSUE: Exposing token in response
    }


@router.post("/reset-password")
async def reset_password(
    token: str,
    new_password: str,
    db: Session = Depends(get_db)
):
    """Reset password with token - SECURITY ISSUE: Weak token validation"""
    success = UserService.reset_password(db, token, new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token"
        )
    return {"message": "Password reset successfully"}


@router.get("/verify/{user_id}")
async def verify_user(user_id: int, db: Session = Depends(get_db)):
    """Verify user email - SECURITY ISSUE: No verification code check"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # SECURITY ISSUE: No verification code validation
    user.is_verified = True
    db.commit()
    
    return {"message": "User verified successfully"}
