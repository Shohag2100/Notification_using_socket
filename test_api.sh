#!/bin/bash

# Test Script for Notification API

BASE_URL="http://localhost:8000/api"

echo "================================"
echo "Notification API Test Script"
echo "================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Test 1: Register User
echo -e "${GREEN}Test 1: Register User${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/account/register/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "password_confirm": "testpass123",
    "first_name": "Test",
    "last_name": "User"
  }')

echo "$REGISTER_RESPONSE" | jq '.'
echo ""

# Test 2: Login
echo -e "${GREEN}Test 2: Login${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/account/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }')

echo "$LOGIN_RESPONSE" | jq '.'

# Extract access token
ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access')
echo "Access Token: $ACCESS_TOKEN"
echo ""

# Test 3: Get Current User
echo -e "${GREEN}Test 3: Get Current User${NC}"
curl -s -X GET "$BASE_URL/account/users/me/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq '.'
echo ""

# Test 4: Get Online Users
echo -e "${GREEN}Test 4: Get Online Users${NC}"
curl -s -X GET "$BASE_URL/account/users/online_users/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq '.'
echo ""

# Test 5: Start Session
echo -e "${GREEN}Test 5: Start Session${NC}"
curl -s -X POST "$BASE_URL/notification/sessions/start_session/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test_session_123"
  }' | jq '.'
echo ""

# Test 6: Get Notifications
echo -e "${GREEN}Test 6: Get Notifications${NC}"
curl -s -X GET "$BASE_URL/notification/notifications/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq '.'
echo ""

echo -e "${GREEN}Tests Completed!${NC}"
echo ""
echo "Note: Make sure the server is running on http://localhost:8000"
echo "Run: python manage.py runserver"
