#!/usr/bin/env python3
"""
Seed script to populate database with sample data
SECURITY ISSUE: Hardcoded admin credentials exposed
"""

import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, Base, engine
from app.models import (
    User, Train, TrainSchedule, Seat, SeatStatus, Coupon, 
    UserRole as UserRoleEnum, TrainType, CoachType
)
from app.core.security import get_password_hash
import logging

logger = logging.getLogger(__name__)


def seed_users(db: Session):
    """Seed sample users"""
    # SECURITY ISSUE: Hardcoded admin password exposed
    users = [
        User(
            username="admin",
            email="admin@railyatrix.com",
            phone="9999999999",
            hashed_password=get_password_hash("admin@123"),  # SECURITY ISSUE: Weak password
            full_name="Admin User",
            is_active=True,
            is_verified=True,
            role=UserRoleEnum.ADMIN
        ),
        User(
            username="testuser1",
            email="testuser1@example.com",
            phone="9876543210",
            hashed_password=get_password_hash("Test@123"),
            full_name="John Doe",
            aadhar_number="123456789012",  # SECURITY ISSUE: Dummy Aadhar exposed
            pan_number="AABCD1234E",  # SECURITY ISSUE: Dummy PAN exposed
            date_of_birth=datetime(1990, 5, 15),
            gender="M",
            address="123 Main St",
            city="Delhi",
            state="Delhi",
            postal_code="110001",
            is_active=True,
            is_verified=True,
            role=UserRoleEnum.USER
        ),
        User(
            username="testuser2",
            email="testuser2@example.com",
            phone="9876543211",
            hashed_password=get_password_hash("Test@123"),
            full_name="Jane Smith",
            aadhar_number="123456789013",
            pan_number="AABCD1234F",
            date_of_birth=datetime(1995, 3, 20),
            gender="F",
            address="456 Oak Ave",
            city="Mumbai",
            state="Maharashtra",
            postal_code="400001",
            is_active=True,
            is_verified=True,
            role=UserRoleEnum.USER
        ),
    ]
    
    db.add_all(users)
    db.commit()
    logger.info(f"Seeded {len(users)} users")


def seed_trains(db: Session):
    """Seed sample trains"""
    trains = [
        Train(
            train_number="12345",
            train_name="Rajdhani Express",
            train_type=TrainType.RAJDHANI,
            source_station="New Delhi",
            destination_station="Mumbai Central",
            total_seats=1200,
            ac_first_seats=50,
            ac_second_seats=100,
            ac_third_seats=300,
            sleeper_seats=400,
            general_seats=350,
            is_active=True
        ),
        Train(
            train_number="22345",
            train_name="Shatabdi Express",
            train_type=TrainType.SHATABDI,
            source_station="New Delhi",
            destination_station="Agra",
            total_seats=800,
            ac_first_seats=40,
            ac_second_seats=80,
            ac_third_seats=200,
            sleeper_seats=0,
            general_seats=480,
            is_active=True
        ),
        Train(
            train_number="32345",
            train_name="InterCity Express",
            train_type=TrainType.INTERCITY,
            source_station="New Delhi",
            destination_station="Jaipur",
            total_seats=900,
            ac_first_seats=30,
            ac_second_seats=70,
            ac_third_seats=250,
            sleeper_seats=350,
            general_seats=200,
            is_active=True
        ),
    ]
    
    db.add_all(trains)
    db.commit()
    logger.info(f"Seeded {len(trains)} trains")
    return trains


def seed_schedules(db: Session, trains: list):
    """Seed train schedules"""
    schedules = []
    
    base_date = datetime.utcnow() + timedelta(days=1)
    
    for train in trains:
        for day_offset in range(30):  # 30 days of schedules
            departure = base_date + timedelta(days=day_offset)
            arrival = departure + timedelta(hours=16)
            
            schedule = TrainSchedule(
                train_id=train.id,
                departure_date=departure,
                arrival_date=arrival,
                departure_time=departure.time(),
                arrival_time=arrival.time(),
                base_fare=500.0 if train.train_type == TrainType.SHATABDI else 800.0,
                ac_first_multiplier=5.0,
                ac_second_multiplier=3.0,
                ac_third_multiplier=2.0,
                sleeper_multiplier=1.5,
                general_multiplier=1.0,
                surge_pricing_enabled=False,
                is_active=True
            )
            schedules.append(schedule)
    
    db.add_all(schedules)
    db.commit()
    logger.info(f"Seeded {len(schedules)} train schedules")
    return schedules


def seed_seats(db: Session, schedules: list):
    """Seed seats for all schedules"""
    seat_count = 0
    
    for schedule in schedules:
        train = schedule.train
        coach_configs = [
            ("A1", CoachType.AC_1, train.ac_first_seats, 5),
            ("A2", CoachType.AC_2, train.ac_second_seats, 6),
            ("A3", CoachType.AC_3, train.ac_third_seats, 8),
            ("S1", CoachType.SLEEPER, train.sleeper_seats, 8),
            ("G1", CoachType.GENERAL, train.general_seats, 10),
        ]
        
        seats = []
        for coach_num, coach_type, total_in_coach, seats_per_row in coach_configs:
            for i in range(1, total_in_coach + 1):
                row = (i - 1) // seats_per_row + 1
                col = (i - 1) % seats_per_row + 1
                
                berth_type = None
                if coach_type in [CoachType.SLEEPER]:
                    berth_types = ["Upper", "Lower", "Side"]
                    berth_type = berth_types[(i - 1) % 3]
                
                seat = Seat(
                    train_id=train.id,
                    schedule_id=schedule.id,
                    coach_number=coach_num,
                    seat_number=f"{coach_num}-{row}-{col}",
                    berth_type=berth_type,
                    coach_type=coach_type,
                    status=SeatStatus.AVAILABLE,
                    base_price=500,
                    final_price=500
                )
                seats.append(seat)
        
        db.add_all(seats)
        seat_count += len(seats)
    
    db.commit()
    logger.info(f"Seeded {seat_count} seats")


def seed_coupons(db: Session):
    """Seed sample coupons"""
    coupons = [
        Coupon(
            code="SAVE10",
            description="Save 10% on all bookings",
            discount_type="percentage",
            discount_value=10,
            max_discount_amount=1000,
            min_booking_amount=1000,
            valid_from=datetime.utcnow(),
            valid_till=datetime.utcnow() + timedelta(days=90),
            is_active=True,
            usage_limit=1000,
            max_per_user=5
        ),
        Coupon(
            code="FIRSTBOOK",
            description="First booking discount - Rs 500 off",
            discount_type="fixed",
            discount_value=500,
            min_booking_amount=2000,
            valid_from=datetime.utcnow(),
            valid_till=datetime.utcnow() + timedelta(days=180),
            is_active=True,
            usage_limit=500,
            max_per_user=1  # SECURITY ISSUE: Can be bypassed
        ),
        Coupon(
            code="EARLYBIRD",
            description="Early booking discount - 15% off",
            discount_type="percentage",
            discount_value=15,
            max_discount_amount=2000,
            min_booking_amount=5000,
            valid_from=datetime.utcnow(),
            valid_till=datetime.utcnow() + timedelta(days=60),
            is_active=True,
            usage_limit=2000,
            max_per_user=3  # SECURITY ISSUE: No enforcement
        ),
    ]
    
    db.add_all(coupons)
    db.commit()
    logger.info(f"Seeded {len(coupons)} coupons")


def main():
    """Run seed script"""
    print("Initializing database...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Clear existing data
        # Be careful with this in production!
        logger.info("Clearing existing data...")
        
        seed_users(db)
        trains = seed_trains(db)
        schedules = seed_schedules(db, trains)
        seed_seats(db, schedules)
        seed_coupons(db)
        
        print("✓ Database seeded successfully!")
        print("\nTest credentials:")
        print("  Admin: admin / admin@123")  # SECURITY ISSUE: Credentials exposed
        print("  User: testuser1 / Test@123")
        print("  User: testuser2 / Test@123")
        
    except Exception as e:
        print(f"✗ Seeding failed: {str(e)}")
        logger.error(f"Seed failed: {str(e)}", exc_info=True)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
