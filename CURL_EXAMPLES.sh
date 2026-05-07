#!/bin/bash
# API Testing Examples with CURL
# Replace localhost:8000 with actual server URL

API_URL="http://localhost:8000/api"
TOKEN=""
USER_ID=2
BOOKING_ID=1
PNR="ABC1234567"

echo "RailYatriX API Testing with CURL"
echo "=================================="

# 1. User Signup
echo -e "\n1. User Signup"
curl -X POST $API_URL/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "full_name": "New User",
    "phone": "9999999999",
    "password": "SecurePass@123"
  }' | jq '.'

# 2. User Login
echo -e "\n2. User Login"
RESPONSE=$(curl -s -X POST $API_URL/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser1",
    "password": "Test@123"
  }')
echo $RESPONSE | jq '.'
TOKEN=$(echo $RESPONSE | jq -r '.access_token')
echo "Token: $TOKEN"

# 3. Admin Login
echo -e "\n3. Admin Login"
ADMIN_RESPONSE=$(curl -s -X POST $API_URL/auth/admin-login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin@123"
  }')
echo $ADMIN_RESPONSE | jq '.'
ADMIN_TOKEN=$(echo $ADMIN_RESPONSE | jq -r '.access_token')

# 4. List Trains
echo -e "\n4. List Trains"
curl -s -X GET "$API_URL/trains/" | jq '.[] | {id, train_number, train_name}' | head -20

# 5. Search Trains
echo -e "\n5. Search Trains"
curl -s -X GET "$API_URL/trains/search/trains?source=Delhi&destination=Mumbai&departure_date=2026-05-15&journey_class=Sleeper" \
  | jq '.' | head -30

# 6. Check Seat Availability
echo -e "\n6. Check Seat Availability"
curl -s -X POST "$API_URL/trains/1/check-seats?schedule_id=1&coach_type=Sleeper&num_seats=2" \
  | jq '.'

# 7. List Active Coupons
echo -e "\n7. List Active Coupons"
curl -s -X GET "$API_URL/coupons/list" | jq '.'

# 8. Validate Coupon
echo -e "\n8. Validate Coupon"
curl -s -X POST $API_URL/coupons/validate \
  -H "Content-Type: application/json" \
  -d '{
    "code": "SAVE10",
    "booking_amount": 5000,
    "coach_class": "Sleeper"
  }' | jq '.'

# 9. Create Booking
echo -e "\n9. Create Booking"
curl -s -X POST "$API_URL/bookings/?user_id=$USER_ID" \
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
  }' | jq '.'

# 10. Get User Bookings
echo -e "\n10. Get User Bookings"
curl -s -X GET "$API_URL/bookings/user/$USER_ID/bookings" | jq '.'

# 11. Get Booking by ID
echo -e "\n11. Get Booking Details"
curl -s -X GET "$API_URL/bookings/$BOOKING_ID?user_id=$USER_ID" | jq '.'

# 12. Get User Profile
echo -e "\n12. Get User Profile"
curl -s -X GET "$API_URL/users/profile/$USER_ID" | jq '.'

# 13. Check PNR Status
echo -e "\n13. Check PNR Status"
curl -s -X POST $API_URL/pnr/check \
  -H "Content-Type: application/json" \
  -d "{\"pnr\": \"$PNR\"}" | jq '.'

# 14. Get PNR Details
echo -e "\n14. Get PNR Details"
curl -s -X GET "$API_URL/pnr/$PNR" | jq '.'

# 15. Admin Dashboard Stats
echo -e "\n15. Admin Dashboard Stats"
curl -s -X GET $API_URL/admin/stats \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq '.'

# 16. List All Users (Admin)
echo -e "\n16. List All Users (Admin)"
curl -s -X GET "$API_URL/admin/users?skip=0&limit=10" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq '.' | head -30

# 17. List All Bookings (Admin)
echo -e "\n17. List All Bookings (Admin)"
curl -s -X GET "$API_URL/admin/bookings?skip=0&limit=10" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq '.'

# 18. Health Check
echo -e "\n18. Health Check"
curl -s -X GET "http://localhost:8000/health" | jq '.'

# 19. API Documentation
echo -e "\n19. API Documentation Available At:"
echo "Swagger UI: http://localhost:8000/docs"
echo "ReDoc: http://localhost:8000/redoc"
echo "OpenAPI: http://localhost:8000/openapi.json"

echo -e "\n=================================="
echo "Testing Complete!"
