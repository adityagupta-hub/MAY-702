from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import UserLogin, TokenResponse, UserCreate, UserResponse
from app.services.user_service import UserService
import logging

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
logger = logging.getLogger(__name__)


@router.post("/signup", response_model=UserResponse)
async def signup(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # SECURITY ISSUE: No rate limiting on signup
    db_user = UserService.get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    db_user = UserService.get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    new_user = UserService.create_user(db, user)
    return new_user


@router.post("/login", response_model=TokenResponse)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """Login user and get access token"""
    # SECURITY ISSUE: No rate limiting on login attempts
    user = UserService.authenticate_user(db, user_login.username, user_login.password)
    if not user:
        # SECURITY ISSUE: Exposing whether username exists
        logger.warning(f"Failed login attempt: {user_login.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    access_token = UserService.create_access_token_for_user(user)
    return TokenResponse(access_token=access_token, user=UserResponse.model_validate(user))


@router.post("/admin-login", response_model=TokenResponse)
async def admin_login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Admin login endpoint
    SECURITY ISSUE: Hardcoded admin credentials in code
    """
    from app.core.config import settings
    
    # SECURITY ISSUE: Checking hardcoded credentials
    if credentials.username == settings.ADMIN_USERNAME and credentials.password == settings.ADMIN_PASSWORD:
        # Create fake admin user
        admin_user = UserService.get_user_by_username(db, "admin")
        if not admin_user:
            admin_user = UserService.create_user(
                db,
                UserCreate(
                    username="admin",
                    email="admin@railyatrix.com",
                    full_name="Admin User",
                    password=settings.ADMIN_PASSWORD
                )
            )
        
        access_token = UserService.create_access_token_for_user(admin_user)
        return TokenResponse(access_token=access_token, user=UserResponse.model_validate(admin_user))
    
    # SECURITY ISSUE: No rate limiting
    logger.warning(f"Failed admin login attempt: {credentials.username}")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid admin credentials"
    )
