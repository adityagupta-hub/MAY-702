#!/usr/bin/env python3
"""
API client examples for testing
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api"

def print_response(title, response):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print(f"Status: {response.status_code}\n")


# Test User Registration
def test_signup():
    url = f"{BASE_URL}/auth/signup"
    payload = {
        "username": "testuser123",
        "email": "testuser123@example.com",
        "full_name": "Test User",
        "phone": "9999888877",
        "password": "SecurePass@123"
    }
    response = requests.post(url, json=payload)
    print_response("User Signup", response)
    return response.json() if response.status_code == 200 else None


# Test User Login
def test_login():
    url = f"{BASE_URL}/auth/login"
    payload = {
        "username": "testuser1",
        "password": "Test@123"
    }
    response = requests.post(url, json=payload)
    print_response("User Login", response)
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


# Test Train Search
def test_train_search():
    url = f"{BASE_URL}/trains/search/trains"
    params = {
        "source": "Delhi",
        "destination": "Mumbai",
        "departure_date": (datetime.utcnow() + timedelta(days=5)).date(),
        "journey_class": "Sleeper"
    }
    response = requests.get(url, params=params)
    print_response("Train Search", response)


# Test Seat Availability
def test_check_seats():
    url = f"{BASE_URL}/trains/1/check-seats"
    params = {
        "schedule_id": 1,
        "coach_type": "Sleeper",
        "num_seats": 2
    }
    response = requests.post(url, params=params)
    print_response("Check Seat Availability", response)


# Test Coupon Validation
def test_validate_coupon():
    url = f"{BASE_URL}/coupons/validate"
    payload = {
        "code": "SAVE10",
        "booking_amount": 5000,
        "coach_class": "Sleeper"
    }
    response = requests.post(url, json=payload)
    print_response("Validate Coupon", response)


# Test Booking Creation
def test_create_booking(token):
    url = f"{BASE_URL}/bookings/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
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
                "email": "john@example.com",
                "is_pwd": False,
                "is_senior_citizen": False,
                "requires_assistance": False
            }
        ],
        "coupon_code": "SAVE10"
    }
    params = {"user_id": 2}
    response = requests.post(url, json=payload, params=params, headers=headers)
    print_response("Create Booking", response)
    if response.status_code == 200:
        return response.json()["id"]
    return None


# Test PNR Check
def test_check_pnr():
    url = f"{BASE_URL}/pnr/check"
    payload = {
        "pnr": "ABC1234567"
    }
    response = requests.post(url, json=payload)
    print_response("Check PNR Status", response)


# Test Admin Login
def test_admin_login():
    url = f"{BASE_URL}/auth/admin-login"
    payload = {
        "username": "admin",
        "password": "admin@123"
    }
    response = requests.post(url, json=payload)
    print_response("Admin Login", response)
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


# Test Admin Stats
def test_admin_stats(admin_token):
    url = f"{BASE_URL}/admin/stats"
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = requests.get(url, headers=headers)
    print_response("Admin Dashboard Stats", response)


# Run all tests
if __name__ == "__main__":
    print("RailYatriX API Testing\n")
    
    # Test without auth
    test_train_search()
    test_validate_coupon()
    test_check_pnr()
    
    # Get token
    token = test_login()
    
    if token:
        # Test with auth
        test_check_seats()
        booking_id = test_create_booking(token)
        
        # Admin tests
        admin_token = test_admin_login()
        if admin_token:
            test_admin_stats(admin_token)
    
    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60)
