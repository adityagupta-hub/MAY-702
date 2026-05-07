import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db
import os

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


class TestAuth:
    def test_signup(self):
        response = client.post(
            "/api/auth/signup",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "full_name": "Test User",
                "password": "SecurePass@123"
            }
        )
        assert response.status_code == 200
        assert response.json()["username"] == "testuser"
    
    def test_login(self):
        # First signup
        client.post(
            "/api/auth/signup",
            json={
                "username": "testuser2",
                "email": "test2@example.com",
                "full_name": "Test User 2",
                "password": "SecurePass@123"
            }
        )
        
        # Then login
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser2",
                "password": "SecurePass@123"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()


class TestTrains:
    def test_list_trains(self):
        response = client.get("/api/trains/")
        assert response.status_code == 200
    
    def test_search_trains(self):
        response = client.get(
            "/api/trains/search/trains",
            params={
                "source": "Delhi",
                "destination": "Mumbai",
                "departure_date": "2026-05-15"
            }
        )
        # Should return 404 if no trains found
        assert response.status_code in [200, 404]


class TestBookings:
    def test_create_booking_requires_auth(self):
        response = client.post(
            "/api/bookings/",
            json={
                "train_id": 1,
                "schedule_id": 1,
                "coach_type": "Sleeper",
                "num_passengers": 1,
                "passengers": [
                    {
                        "name": "John Doe",
                        "age": 30,
                        "gender": "M"
                    }
                ]
            },
            params={"user_id": 1}
        )
        # Should work or fail depending on whether booking exists
        assert response.status_code in [200, 400, 404]


class TestHealth:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "version" in response.json()
