# RailYatriX Development Guide

## Project Overview

RailYatriX is a production-grade Railway Ticket Booking System backend built with FastAPI, designed to simulate a real-world railway reservation platform similar to IRCTC.

## Directory Structure

```
RailYatriX/
├── app/                           # Main application package
│   ├── core/
│   │   ├── config.py             # Settings and configuration
│   │   ├── database.py           # Database setup and session
│   │   ├── security.py           # JWT and password utilities
│   │   └── __init__.py
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py               # User model
│   │   ├── train.py              # Train and schedule models
│   │   ├── booking.py            # Booking model
│   │   ├── passenger.py          # Passenger model
│   │   ├── payment.py            # Payment model
│   │   ├── pnr.py                # PNR tracking model
│   │   ├── seat.py               # Seat model
│   │   ├── notification.py       # Notification model
│   │   ├── coupon.py             # Coupon model
│   │   ├── audit_log.py          # Audit logging model
│   │   └── __init__.py
│   │
│   ├── schemas/                   # Pydantic request/response schemas
│   │   ├── user.py               # User schemas
│   │   ├── train.py              # Train schemas
│   │   ├── booking.py            # Booking schemas
│   │   ├── passenger.py          # Passenger schemas
│   │   ├── payment.py            # Payment schemas
│   │   ├── pnr.py                # PNR schemas
│   │   ├── coupon.py             # Coupon schemas
│   │   ├── notification.py       # Notification schemas
│   │   ├── admin.py              # Admin schemas
│   │   └── __init__.py
│   │
│   ├── routers/                   # API route handlers
│   │   ├── auth.py               # Authentication endpoints
│   │   ├── users.py              # User profile endpoints
│   │   ├── trains.py             # Train search endpoints
│   │   ├── bookings.py           # Booking endpoints
│   │   ├── payments.py           # Payment endpoints
│   │   ├── coupons.py            # Coupon endpoints
│   │   ├── pnr.py                # PNR tracking endpoints
│   │   ├── admin.py              # Admin endpoints
│   │   └── __init__.py
│   │
│   ├── services/                  # Business logic layer
│   │   ├── user_service.py       # User operations
│   │   ├── train_service.py      # Train operations
│   │   ├── booking_service.py    # Booking operations
│   │   ├── payment_service.py    # Payment operations
│   │   ├── coupon_service.py     # Coupon operations
│   │   └── __init__.py
│   │
│   ├── utils/                     # Utility functions
│   │   ├── audit.py              # Audit logging
│   │   ├── notifications.py      # Email/SMS service
│   │   ├── file_handling.py      # File upload/export
│   │   └── __init__.py
│   │
│   ├── middleware/                # Custom middleware
│   │   └── __init__.py
│   │
│   ├── tasks/                     # Celery background tasks
│   │   ├── celery.py             # Celery app and tasks
│   │   └── __init__.py
│   │
│   ├── main.py                   # FastAPI application entry
│   └── __init__.py
│
├── tests/                         # Unit and integration tests
│   ├── test_api.py               # API tests
│   ├── conftest.py               # Pytest configuration
│   └── __init__.py
│
├── scripts/                       # Utility scripts
│   ├── seed_db.py                # Database seeding
│   ├── migrate.py                # Database migrations
│   ├── test_api.py               # API testing script
│   ├── startup.sh                # Startup script
│   ├── setup_dev.sh              # Development setup
│   └── __init__.py
│
├── .github/
│   └── workflows/
│       └── ci.yml                # GitHub Actions CI/CD
│
├── Dockerfile                     # Container configuration
├── docker-compose.yml             # Multi-container orchestration
├── requirements.txt               # Python dependencies
├── pytest.ini                     # Pytest configuration
├── .env                          # Environment variables
├── .env.example                  # Example env file
├── .gitignore                    # Git ignore rules
├── README.md                     # Project documentation
├── SECURITY.md                   # Security documentation
├── CURL_EXAMPLES.sh              # CURL request examples
└── DEVELOPMENT.md                # This file
```

## Code Style and Standards

### Naming Conventions

- **Models**: PascalCase (e.g., `User`, `TrainSchedule`)
- **Functions/Methods**: snake_case (e.g., `get_user_by_id`)
- **Constants**: UPPER_CASE (e.g., `MAX_FILE_SIZE`)
- **Private**: prefix with `_` (e.g., `_process_payment`)

### Import Organization

```python
# 1. Standard library
import os
import sys
from datetime import datetime

# 2. Third-party libraries
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String

# 3. Local imports
from app.core.database import Base, get_db
from app.models import User
from app.services import UserService
```

### Docstrings

Use Google-style docstrings:

```python
def create_booking(db: Session, user_id: int, booking_data: dict) -> Booking:
    """
    Create a new train booking.
    
    Args:
        db: Database session
        user_id: ID of the user making the booking
        booking_data: Booking details dictionary
    
    Returns:
        Booking: Created booking object
    
    Raises:
        ValueError: If invalid booking data
        HTTPException: If booking fails
    """
    pass
```

## Adding New Features

### 1. Create Database Model

**File**: `app/models/new_model.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class NewEntity(Base):
    __tablename__ = "new_entities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    related_items = relationship("RelatedItem", back_populates="entity")
```

### 2. Create Pydantic Schema

**File**: `app/schemas/new_schema.py`

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class NewEntityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

class NewEntityCreate(NewEntityBase):
    pass

class NewEntityResponse(NewEntityBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
```

### 3. Create Service Layer

**File**: `app/services/new_service.py`

```python
from sqlalchemy.orm import Session
from app.models import NewEntity
from app.schemas.new_schema import NewEntityCreate

class NewEntityService:
    @staticmethod
    def create(db: Session, entity_data: NewEntityCreate) -> NewEntity:
        """Create new entity"""
        db_entity = NewEntity(**entity_data.model_dump())
        db.add(db_entity)
        db.commit()
        db.refresh(db_entity)
        return db_entity
```

### 4. Create API Router

**File**: `app/routers/new_entity.py`

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.new_schema import NewEntityCreate, NewEntityResponse
from app.services.new_service import NewEntityService

router = APIRouter(prefix="/api/entities", tags=["Entities"])

@router.post("/", response_model=NewEntityResponse)
async def create_entity(
    entity_data: NewEntityCreate,
    db: Session = Depends(get_db)
):
    """Create new entity"""
    return NewEntityService.create(db, entity_data)
```

### 5. Register Router

Update `app/routers/__init__.py`:

```python
from .new_entity import router as new_entity_router

__all__ = [
    # ... existing routers
    "new_entity_router"
]
```

Update `app/main.py`:

```python
from app.routers import new_entity_router

app.include_router(new_entity_router)
```

### 6. Write Tests

**File**: `tests/test_new_entity.py`

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestNewEntity:
    def test_create_entity(self):
        response = client.post(
            "/api/entities/",
            json={"name": "Test Entity"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Test Entity"
```

## Common Patterns

### Authentication Protected Endpoint

```python
from app.core.security import verify_token
from fastapi import Header, HTTPException

@router.get("/protected")
async def protected_endpoint(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    if not authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = payload.get("user_id")
    return {"user_id": user_id}
```

### Pagination

```python
@router.get("/items")
async def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    items = db.query(Item).offset(skip).limit(limit).all()
    return items
```

### Background Task

```python
from app.tasks.celery import send_email_task

@router.post("/trigger-email")
async def trigger_email(user_id: int):
    send_email_task.delay(user_id)
    return {"message": "Email task queued"}
```

## Database Operations

### Query Examples

```python
# Get single item
user = db.query(User).filter(User.id == 1).first()

# Get multiple items
users = db.query(User).all()

# Filter with conditions
active_users = db.query(User).filter(User.is_active == True).all()

# Multiple conditions
bookings = db.query(Booking).filter(
    and_(Booking.user_id == user_id, Booking.status == "confirmed")
).all()

# Order and limit
recent_bookings = db.query(Booking).order_by(
    Booking.created_at.desc()
).limit(10).all()

# Count
total = db.query(User).count()

# Update
db.query(User).filter(User.id == 1).update({"is_active": False})
db.commit()

# Delete
db.query(User).filter(User.id == 1).delete()
db.commit()
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific file
pytest tests/test_api.py

# Run specific test
pytest tests/test_api.py::TestAuth::test_login

# With coverage
pytest --cov=app tests/

# Verbose output
pytest -v

# Stop on first failure
pytest -x

# Show print statements
pytest -s
```

### Writing Tests

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def sample_user():
    """Fixture for sample user"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@123"
    }

def test_create_user(sample_user):
    """Test user creation"""
    response = client.post("/api/auth/signup", json=sample_user)
    assert response.status_code == 200
    assert response.json()["username"] == sample_user["username"]
```

## Debugging

### Using Python Debugger

```python
import pdb

@router.get("/debug-route")
async def debug_route():
    pdb.set_trace()  # Execution will pause here
    return {"status": "ok"}
```

### Logging

```python
import logging

logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")
```

### Viewing Logs

```bash
# Docker
docker-compose logs -f api

# Specific service
docker-compose logs -f celery_worker

# With filtering
docker-compose logs -f api | grep "ERROR"
```

## Performance Optimization

### Database Query Optimization

```python
# Use select for specific columns
query = db.query(User.id, User.username).all()

# Use relationships efficiently
bookings = db.query(Booking).options(
    joinedload(Booking.user)
).all()

# Use exists() for existence checks
exists = db.query(
    db.query(User).filter(User.id == 1).exists()
).scalar()

# Batch operations
db.query(Booking).filter(Booking.status == "pending").update(
    {"status": "expired"},
    synchronize_session=False
)
```

### Caching

```python
from app.core.config import settings
import redis

cache = redis.from_url(settings.REDIS_URL)

def get_cached_value(key):
    value = cache.get(key)
    if value:
        return value
    # Compute and cache
    value = expensive_operation()
    cache.setex(key, 3600, value)  # Cache for 1 hour
    return value
```

## Troubleshooting

### Common Issues

**Issue**: Database connection refused
```bash
# Check PostgreSQL is running
docker-compose ps

# Restart database
docker-compose restart db

# Check database logs
docker-compose logs db
```

**Issue**: Redis connection refused
```bash
# Restart Redis
docker-compose restart redis

# Check connection
docker exec railyatrix_redis redis-cli ping
```

**Issue**: Celery tasks not executing
```bash
# Check worker is running
docker-compose ps celery_worker

# View worker logs
docker-compose logs celery_worker

# Restart worker
docker-compose restart celery_worker
```

## Deployment

### Production Checklist

- [ ] Set environment variables from .env
- [ ] Enable HTTPS/TLS
- [ ] Configure production-grade database
- [ ] Setup Redis cluster
- [ ] Enable rate limiting
- [ ] Configure monitoring
- [ ] Setup logging aggregation
- [ ] Enable backup strategies
- [ ] Security scanning
- [ ] Load balancing

### Docker Deployment

```bash
# Build image
docker build -t railyatrix:1.0.0 .

# Push to registry
docker push registry.example.com/railyatrix:1.0.0

# Deploy with docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/docs/)

---

**Last Updated**: May 2026
