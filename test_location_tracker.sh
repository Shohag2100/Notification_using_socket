#!/bin/bash
# Location Tracker - cURL Testing Examples
# Run these commands in terminal to test the location tracker API

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BASE_URL="http://localhost:8000/api/notification"
ALICE_TOKEN="your_alice_token_here"
BOB_TOKEN="your_bob_token_here"

echo -e "${BLUE}Location Tracker - cURL Testing${NC}\n"

# ============================================================================
# STEP 1: Update Alice's Location
# ============================================================================
echo -e "${GREEN}1. Update Alice's Location${NC}"
curl -X POST "$BASE_URL/locations/update_location/" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10.5,
    "altitude": 150.0,
    "address": "123 Main Street, New York",
    "city": "New York",
    "country": "United States"
  }' \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 2: Get Alice's Location
# ============================================================================
echo -e "${GREEN}2. Get Alice's Location${NC}"
curl -X GET "$BASE_URL/locations/my_location/" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 3: Update Bob's Location (nearby but different)
# ============================================================================
echo -e "${GREEN}3. Update Bob's Location (nearby Alice)${NC}"
curl -X POST "$BASE_URL/locations/update_location/" \
  -H "Authorization: Bearer $BOB_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 40.7138,
    "longitude": -74.0065,
    "accuracy": 12.0,
    "altitude": 155.0,
    "address": "456 Oak Avenue, New York",
    "city": "New York",
    "country": "United States"
  }' \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 4: Get Bob's Location
# ============================================================================
echo -e "${GREEN}4. Get Bob's Location${NC}"
curl -X GET "$BASE_URL/locations/my_location/" \
  -H "Authorization: Bearer $BOB_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 5: Find Nearby Users (5 km radius)
# ============================================================================
echo -e "${GREEN}5. Find Nearby Users (5 km radius around Alice)${NC}"
curl -X GET "$BASE_URL/locations/nearby_users/?radius=5" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 6: Find Nearby Users (10 km radius)
# ============================================================================
echo -e "${GREEN}6. Find Nearby Users (10 km radius around Alice)${NC}"
curl -X GET "$BASE_URL/locations/nearby_users/?radius=10" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 7: Get Bob's Location using user_id (Alice viewing Bob)
# ============================================================================
echo -e "${GREEN}7. Get Bob's Location (Alice viewing Bob's location)${NC}"
curl -X GET "$BASE_URL/locations/user_location/?user_id=2" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 8: Test Coordinate Validation (Invalid Coordinates)
# ============================================================================
echo -e "${GREEN}8. Test Coordinate Validation (Invalid - should fail)${NC}"
curl -X POST "$BASE_URL/locations/update_location/" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 95.0,
    "longitude": 200.0
  }' \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 9: Test Missing Required Fields
# ============================================================================
echo -e "${GREEN}9. Test Missing Required Fields (should fail)${NC}"
curl -X POST "$BASE_URL/locations/update_location/" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "address": "Some Address"
  }' \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 10: Test Authentication (should fail without token)
# ============================================================================
echo -e "${GREEN}10. Test Authentication (no token - should fail)${NC}"
curl -X GET "$BASE_URL/locations/my_location/" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 11: Update location to different city
# ============================================================================
echo -e "${GREEN}11. Update Alice's Location to Different City${NC}"
curl -X POST "$BASE_URL/locations/update_location/" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 34.0522,
    "longitude": -118.2437,
    "accuracy": 15.0,
    "altitude": 100.0,
    "address": "Downtown Los Angeles",
    "city": "Los Angeles",
    "country": "United States"
  }' \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# STEP 12: Find Nearby Users (should be empty now)
# ============================================================================
echo -e "${GREEN}12. Find Nearby Users (Alice in LA, Bob in NY - should be empty)${NC}"
curl -X GET "$BASE_URL/locations/nearby_users/?radius=5" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -w "\nHTTP Status: %{http_code}\n\n"

# ============================================================================
# Pretty print helper function (optional)
# ============================================================================
echo -e "${BLUE}Helper: Format JSON output with jq${NC}"
echo "Example: curl ... | jq ."
echo ""

# ============================================================================
# WebSocket Testing with wscat (if installed)
# ============================================================================
echo -e "${BLUE}WebSocket Testing (requires wscat: npm install -g wscat)${NC}"
echo "Run: wscat -c ws://localhost:8000/ws/notifications/"
echo ""
echo "Then send:"
echo '{
  "type": "update_location",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "accuracy": 10,
  "altitude": 150,
  "address": "New York City",
  "city": "New York",
  "country": "United States"
}'
echo ""

echo -e "${GREEN}Testing Complete!${NC}"
