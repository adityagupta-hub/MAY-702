from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = "RailYatriX"
    PROJECT_VERSION: str = "1.0.0"
    DEBUG: bool = True  # SECURITY ISSUE: Debug enabled in production
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str = "postgresql://railyatrix:railyatrix123@localhost:5432/railyatrix_db"
    SQLALCHEMY_ECHO: bool = False
    
    # JWT (SECURITY ISSUE: Hardcoded secret)
    SECRET_KEY: str = "super_secret_railway_key_12345678_do_not_use_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # CORS (SECURITY ISSUE: Overly permissive)
    CORS_ORIGINS: List[str] = ["*"]
    
    # Admin (SECURITY ISSUE: Hardcoded credentials)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin@123"
    ADMIN_EMAIL: str = "admin@railyatrix.com"
    
    # Email Configuration
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = "support@railyatrix.com"
    SMTP_PASSWORD: str = "test_password_123"
    
    # Payment
    PAYMENT_API_KEY: str = "fake_payment_key_12345"
    PAYMENT_SECRET: str = "fake_secret_key"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Logging
    LOG_LEVEL: str = "DEBUG"
    
    # AWS S3 (SECURITY ISSUE: Fake credentials exposed)
    AWS_ACCESS_KEY_ID: str = "AKIA12345FAKEACCESSKEY"
    AWS_SECRET_ACCESS_KEY: str = "fake/secret/key/with/slashes/for/testing"
    AWS_S3_BUCKET: str = "railyatrix-uploads"
    AWS_S3_REGION: str = "us-east-1"
    
    # Rate Limiting (SECURITY ISSUE: Disabled)
    RATE_LIMIT_ENABLED: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
