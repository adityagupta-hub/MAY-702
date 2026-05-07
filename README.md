# RailYatriX - Railway Ticket Booking System Backend

Production-style Railway Ticket Booking System backend API similar to IRCTC, built with Python FastAPI.

## Features

✓ User Authentication & JWT  
✓ Role-based Access Control (Admin/User/Agent)  
✓ Train Search & Booking  
✓ Seat Availability & Management  
✓ Multi-passenger Booking  
✓ Payment Integration (Fake Gateway)  
✓ PNR Tracking & Status  
✓ Ticket Cancellation & Refunds  
✓ Coupon & Discount System  
✓ Waitlist & RAC (Reservation Against Cancellation)  
✓ Live Train Status (WebSocket ready)  
✓ Admin Dashboard  
✓ Audit Logs  
✓ Email/SMS Notifications  
✓ Celery Background Jobs  
✓ Redis Caching  
✓ Docker Containerization  
✓ CI/CD with GitHub Actions  

## Tech Stack

- **Backend**: Python 3.11, FastAPI
- **Database**: PostgreSQL 15
- **Cache/Queue**: Redis 7
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT with jose
- **Password**: bcrypt
- **Background Jobs**: Celery
- **Task Scheduling**: Celery Beat
- **Container**: Docker & Docker Compose
- **CI/CD**: GitHub Actions
- **API Docs**: Swagger/OpenAPI

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15
- Redis 7

### Using Docker Compose (Recommended)

```bash
# Clone repository
git clone <repo-url>
cd RailYatriX

# Start all services
docker-compose up -d

# Wait for services to be ready
docker-compose logs -f api

# Access API
http://localhost:8000

# API Documentation
http://localhost:8000/docs  (Swagger UI)
http://localhost:8000/redoc (ReDoc)
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Initialize database
python scripts/seed_db.py

# Run server
uvicorn app.main:app --reload

# Run Celery worker (in another terminal)
celery -A app.tasks.celery worker --loglevel=info

# Run Celery Beat (in another terminal)
celery -A app.tasks.celery beat --loglevel=info
```

## API Endpoints

### Authentication
```bash
POST /api/auth/signup                # User registration
POST /api/auth/login                 # User login
POST /api/auth/admin-login          # Admin login
POST /api/auth/forgot-password       # Request password reset
POST /api/auth/reset-password        # Reset password
```

### Trains
```bash
GET  /api/trains/                   # List all trains
GET  /api/trains/{train_id}         # Get train details
GET  /api/trains/search/trains      # Search trains
POST /api/trains/{train_id}/check-seats  # Check seat availability
```

### Bookings
```bash
POST /api/bookings/                 # Create booking
GET  /api/bookings/{booking_id}     # Get booking details
GET  /api/bookings/pnr/{pnr}        # Get booking by PNR
GET  /api/bookings/user/{user_id}/bookings  # User bookings
POST /api/bookings/{booking_id}/cancel      # Cancel booking
POST /api/bookings/{booking_id}/apply-coupon # Apply coupon
```

### Payments
```bash
POST /api/payments/initiate         # Initiate payment
POST /api/payments/callback         # Payment gateway callback
GET  /api/payments/status/{payment_id}     # Payment status
POST /api/payments/refund           # Request refund
GET  /api/payments/history/{user_id}       # Payment history
```

### PNR
```bash
POST /api/pnr/check                 # Check PNR status
GET  /api/pnr/{pnr}                 # Get PNR details
```

### Coupons
```bash
GET  /api/coupons/list              # List active coupons
POST /api/coupons/validate          # Validate coupon code
```

### Admin
```bash
GET  /api/admin/stats               # Dashboard statistics
GET  /api/admin/users               # List all users
GET  /api/admin/bookings            # List all bookings
POST /api/admin/reports/export      # Export reports
POST /api/admin/{user_id}/disable   # Disable user account
GET  /api/admin/trains/performance  # Train performance metrics
POST /api/admin/send-notification   # Send admin notification
```

## Test Data

Default test credentials (after seeding):

```
Admin Account:
  Username: admin
  Email: admin@railyatrix.com
  Password: admin@123

Test Users:
  Username: testuser1
  Email: testuser1@example.com
  Password: Test@123

  Username: testuser2
  Email: testuser2@example.com
  Password: Test@123
```

Sample Coupons:
- `SAVE10` - Save 10% on all bookings
- `FIRSTBOOK` - Rs 500 off first booking
- `EARLYBIRD` - 15% off early bookings

## Example API Requests

### User Registration
```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "full_name": "New User",
    "phone": "9999999999",
    "password": "SecurePass@123"
  }'
```

### Search Trains
```bash
curl -X GET "http://localhost:8000/api/trains/search/trains?source=Delhi&destination=Mumbai&departure_date=2026-05-15&journey_class=Sleeper"
```

### Create Booking
```bash
curl -X POST http://localhost:8000/api/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "train_id": 1,
    "schedule_id": 1,
    "coach_type": "Sleeper",
    "num_passengers": 1,
    "passengers": [
      {
        "name": "John Doe",
        "age": 30,
        "gender": "M",
        "aadhar_number": "123456789012",
        "phone_number": "9999999999",
        "email": "john@example.com"
      }
    ],
    "coupon_code": "SAVE10"
  }' \
  -G -d 'user_id=2'
```

### Check PNR Status
```bash
curl -X POST http://localhost:8000/api/pnr/check \
  -H "Content-Type: application/json" \
  -d '{"pnr": "ABC1234567"}'
```

### Admin Dashboard Stats
```bash
curl -X GET http://localhost:8000/api/admin/stats \
  -H "Authorization: Bearer <admin_token>"
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api.py -v

# Run specific test
pytest tests/test_api.py::TestAuth::test_login -v
```

## Running Tests via API

```bash
python scripts/test_api.py
```

## Database Migrations

Using SQLAlchemy directly. For Alembic migrations:

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Add new column"

# Apply migration
alembic upgrade head
```

## Environment Variables

Key environment variables (see `.env` for all):

```
DATABASE_URL=postgresql://user:password@db:5432/railyatrix_db
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your_secret_key_here
DEBUG=True/False
ENVIRONMENT=development/production
CORS_ORIGINS=["http://localhost:3000"]
```

## Architecture

```
RailYatriX/
├── app/
│   ├── core/              # Core configs (database, security)
│   ├── models/            # SQLAlchemy ORM models
│   ├── schemas/           # Pydantic request/response schemas
│   ├── routers/           # API route handlers
│   ├── services/          # Business logic layer
│   ├── middleware/        # Custom middleware
│   ├── utils/             # Utility functions
│   ├── tasks/             # Celery background tasks
│   └── main.py            # FastAPI application entry point
├── tests/                 # Unit and integration tests
├── scripts/               # Utility scripts (seed, migrations)
├── .github/workflows/     # CI/CD pipelines
├── Dockerfile             # Container configuration
├── docker-compose.yml     # Multi-container setup
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
└── README.md              # This file
```

## Known Limitations

- Payment integration is simulated (fake gateway)
- Email/SMS sending is logged to console (not actual sending)
- WebSocket support for live train status not implemented yet
- File uploads for ID proofs are stored locally
- Session management uses in-memory storage
- Horizontal scaling not implemented

## Security Considerations

⚠️ **IMPORTANT**: This is a demonstration/training application. The code includes intentional security vulnerabilities for educational purposes:

- Hardcoded secrets and credentials
- SQL injection vulnerabilities
- Missing authentication on some endpoints
- Insecure password reset implementation
- File upload vulnerabilities
- Command injection in report generation
- IDOR vulnerabilities
- Exposed sensitive data in logs and responses
- Weak CORS configuration
- No rate limiting
- Disabled debug mode in production

**DO NOT use this code in production without addressing these issues.**

## Production Checklist

For production deployment:

- [ ] Set strong random `SECRET_KEY`
- [ ] Enable HTTPS/TLS
- [ ] Implement proper rate limiting
- [ ] Add input validation and sanitization
- [ ] Secure file uploads
- [ ] Implement proper logging without sensitive data
- [ ] Set `DEBUG=False`
- [ ] Restrict CORS origins
- [ ] Implement API authentication properly
- [ ] Add authorization checks
- [ ] Encrypt sensitive data at rest
- [ ] Use environment secrets management
- [ ] Implement monitoring and alerting
- [ ] Add WAF (Web Application Firewall)
- [ ] Regular security audits
- [ ] Dependency vulnerability scanning

## Development

### Adding New Features

1. Create model in `app/models/`
2. Create schema in `app/schemas/`
3. Create service in `app/services/`
4. Create router in `app/routers/`
5. Write tests in `tests/`

### Code Style

```bash
# Format code
black app/

# Sort imports
isort app/

# Lint
flake8 app/

# Type checking
mypy app/
```

## Troubleshooting

### Database connection failed
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify credentials

### Redis connection failed
- Ensure Redis is running
- Check REDIS_URL in .env

### Celery tasks not working
- Check Celery worker is running
- Verify Redis connection
- Check task logs

## Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: support@railyatrix.com

## Acknowledgments

- Built with FastAPI
- Database: PostgreSQL
- Cache: Redis
- Background jobs: Celery
- Inspired by IRCTC Railway Reservation System

---

**Last Updated**: May 2026  
**Version**: 1.0.0  
**Status**: MVP (Minimum Viable Product)
