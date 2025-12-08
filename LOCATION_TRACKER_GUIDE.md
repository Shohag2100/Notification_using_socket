# Location Tracker Feature Guide

## Overview

The Location Tracker feature allows users to share their real-time GPS location within the app. This includes:
- Updating current location with GPS coordinates
- Sharing location details (address, city, country)
- Finding nearby users within a specified radius
- Real-time location broadcasting via WebSocket

## Database Model

### UserLocation Model

```python
class UserLocation(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    latitude = models.FloatField()  # -90 to 90
    longitude = models.FloatField()  # -180 to 180
    accuracy = models.FloatField(null=True, blank=True)  # meters
    altitude = models.FloatField(null=True, blank=True)  # meters
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

## REST API Endpoints

### 1. Update User Location

**Endpoint:** `POST /api/notification/locations/update_location/`

**Authentication:** Required (Bearer token)

**Request Body:**
```json
{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10.5,
    "altitude": 150.0,
    "address": "123 Main Street, New York",
    "city": "New York",
    "country": "United States"
}
```

**Required Fields:**
- `latitude` (float): -90 to 90
- `longitude` (float): -180 to 180

**Optional Fields:**
- `accuracy` (float): GPS accuracy in meters
- `altitude` (float): Elevation in meters
- `address` (string): Full address
- `city` (string): City name
- `country` (string): Country name

**Response (201 Created or 200 OK):**
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "alice",
        "email": "alice@example.com"
    },
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10.5,
    "altitude": 150.0,
    "address": "123 Main Street, New York",
    "city": "New York",
    "country": "United States",
    "updated_at": "2024-01-01T12:30:00Z",
    "created_at": "2024-01-01T12:00:00Z"
}
```

### 2. Get Current User's Location

**Endpoint:** `GET /api/notification/locations/my_location/`

**Authentication:** Required (Bearer token)

**Response (200 OK):**
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "alice",
        "email": "alice@example.com"
    },
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10.5,
    "altitude": 150.0,
    "address": "123 Main Street, New York",
    "city": "New York",
    "country": "United States",
    "updated_at": "2024-01-01T12:30:00Z",
    "created_at": "2024-01-01T12:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
    "detail": "Location not found"
}
```

### 3. Find Nearby Users

**Endpoint:** `GET /api/notification/locations/nearby_users/?radius=5`

**Authentication:** Required (Bearer token)

**Query Parameters:**
- `radius` (optional, default: 5): Search radius in kilometers

**Response (200 OK):**
```json
{
    "radius_km": 5,
    "center": {
        "latitude": 40.7128,
        "longitude": -74.0060
    },
    "nearby_users": [
        {
            "id": 2,
            "user": {
                "id": 2,
                "username": "bob",
                "email": "bob@example.com"
            },
            "latitude": 40.7138,
            "longitude": -74.0065,
            "accuracy": 12.0,
            "altitude": 155.0,
            "address": "456 Oak Avenue, New York",
            "city": "New York",
            "country": "United States",
            "updated_at": "2024-01-01T12:28:00Z",
            "created_at": "2024-01-01T12:05:00Z"
        }
    ]
}
```

### 4. Get Specific User's Location

**Endpoint:** `GET /api/notification/locations/user_location/?user_id=2`

**Authentication:** Required (Bearer token)

**Query Parameters:**
- `user_id` (required): The ID of the user whose location to retrieve

**Response (200 OK):**
```json
{
    "id": 2,
    "user": {
        "id": 2,
        "username": "bob",
        "email": "bob@example.com"
    },
    "latitude": 40.7138,
    "longitude": -74.0065,
    "accuracy": 12.0,
    "altitude": 155.0,
    "address": "456 Oak Avenue, New York",
    "city": "New York",
    "country": "United States",
    "updated_at": "2024-01-01T12:28:00Z",
    "created_at": "2024-01-01T12:05:00Z"
}
```

## WebSocket Real-time Location Updates

### Connect to WebSocket

```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

socket.onopen = () => {
    console.log('WebSocket connected');
};

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};

socket.onerror = (error) => {
    console.error('WebSocket Error:', error);
};

socket.onclose = () => {
    console.log('WebSocket closed');
};
```

### Send Location Update via WebSocket

```javascript
socket.send(JSON.stringify({
    type: 'update_location',
    latitude: 40.7128,
    longitude: -74.0060,
    accuracy: 10.5,
    altitude: 150.0,
    address: '123 Main Street, New York',
    city: 'New York',
    country: 'United States'
}));
```

### Receive Location Update Confirmation

```json
{
    "type": "location_updated",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "city": "New York",
    "country": "United States",
    "status": "success"
}
```

### Receive Broadcast of Other User's Location Update

When another user updates their location, you'll receive:

```json
{
    "type": "user_location_updated",
    "user_id": 2,
    "username": "bob",
    "latitude": 40.7138,
    "longitude": -74.0065,
    "city": "New York",
    "country": "United States",
    "timestamp": "2024-01-01T12:28:00Z"
}
```

## Testing in Postman

### Step 1: Update Location (Alice)

1. **URL:** `POST http://localhost:8000/api/notification/locations/update_location/`
2. **Headers:**
   - `Authorization: Bearer <alice_access_token>`
   - `Content-Type: application/json`
3. **Body:**
```json
{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10.5,
    "altitude": 150.0,
    "address": "123 Main Street, New York",
    "city": "New York",
    "country": "United States"
}
```
4. **Expected Status:** 201 Created (first time) or 200 OK (update)

### Step 2: Get Your Location

1. **URL:** `GET http://localhost:8000/api/notification/locations/my_location/`
2. **Headers:**
   - `Authorization: Bearer <alice_access_token>`
3. **Expected Status:** 200 OK

### Step 3: Update Location (Bob)

1. **URL:** `POST http://localhost:8000/api/notification/locations/update_location/`
2. **Headers:**
   - `Authorization: Bearer <bob_access_token>`
3. **Body:**
```json
{
    "latitude": 40.7138,
    "longitude": -74.0065,
    "accuracy": 12.0,
    "altitude": 155.0,
    "address": "456 Oak Avenue, New York",
    "city": "New York",
    "country": "United States"
}
```

### Step 4: Find Nearby Users (5 km radius)

1. **URL:** `GET http://localhost:8000/api/notification/locations/nearby_users/?radius=5`
2. **Headers:**
   - `Authorization: Bearer <alice_access_token>`
3. **Expected Status:** 200 OK
4. **Expected Result:** Should show Bob's location since he's within 5 km

### Step 5: Get Bob's Location

1. **URL:** `GET http://localhost:8000/api/notification/locations/user_location/?user_id=2`
2. **Headers:**
   - `Authorization: Bearer <alice_access_token>`
3. **Expected Status:** 200 OK

## JavaScript/Frontend Examples

### Update Location Using Browser's Geolocation API

```javascript
// Get user's location and send to server
navigator.geolocation.getCurrentPosition(
    (position) => {
        const { latitude, longitude, accuracy, altitude } = position.coords;
        
        // Send via REST API
        fetch('/api/notification/locations/update_location/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                latitude,
                longitude,
                accuracy,
                altitude,
                address: 'Address from reverse geocoding',
                city: 'City name',
                country: 'Country name'
            })
        })
        .then(res => res.json())
        .then(data => console.log('Location updated:', data))
        .catch(err => console.error('Error:', err));
    },
    (error) => {
        console.error('Geolocation error:', error);
    },
    {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
    }
);
```

### Continuous Location Tracking

```javascript
let locationWatchId = navigator.geolocation.watchPosition(
    (position) => {
        const { latitude, longitude, accuracy } = position.coords;
        
        // Send location update every time position changes
        socket.send(JSON.stringify({
            type: 'update_location',
            latitude,
            longitude,
            accuracy,
            city: 'Current city',
            country: 'Current country'
        }));
    },
    (error) => {
        console.error('Geolocation error:', error);
    },
    {
        enableHighAccuracy: true,
        timeout: 5000,
        maximumAge: 0
    }
);

// Stop tracking
function stopLocationTracking() {
    navigator.geolocation.clearWatch(locationWatchId);
}
```

### Get Nearby Users and Display on Map

```javascript
fetch('/api/notification/locations/nearby_users/?radius=10', {
    headers: {
        'Authorization': `Bearer ${accessToken}`
    }
})
.then(res => res.json())
.then(data => {
    console.log('User location:', data.center);
    console.log('Nearby users:', data.nearby_users);
    
    // Display on map using Leaflet or Google Maps
    data.nearby_users.forEach(user => {
        console.log(`${user.user.username} at (${user.latitude}, ${user.longitude})`);
    });
})
.catch(err => console.error('Error:', err));
```

## Reverse Geocoding (Address Lookup)

To convert coordinates to address, use a reverse geocoding API:

### Using Google Maps API

```javascript
function reverseGeocode(latitude, longitude) {
    const apiKey = 'YOUR_GOOGLE_MAPS_API_KEY';
    const url = `https://maps.googleapis.com/maps/api/geocode/json?latlng=${latitude},${longitude}&key=${apiKey}`;
    
    fetch(url)
        .then(res => res.json())
        .then(data => {
            const address = data.results[0]?.formatted_address;
            const components = data.results[0]?.address_components || [];
            
            const city = components.find(c => c.types.includes('locality'))?.long_name || '';
            const country = components.find(c => c.types.includes('country'))?.long_name || '';
            
            return {
                address,
                city,
                country
            };
        });
}
```

### Using Nominatim (OpenStreetMap - Free)

```javascript
function reverseGeocode(latitude, longitude) {
    const url = `https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}`;
    
    fetch(url)
        .then(res => res.json())
        .then(data => {
            return {
                address: data.address?.road || data.display_name,
                city: data.address?.city || data.address?.town,
                country: data.address?.country
            };
        });
}
```

## Privacy & Security Considerations

1. **Location Privacy:** Only share location with trusted users
2. **GPS Accuracy:** Accuracy field indicates precision in meters (lower = more accurate)
3. **Data Retention:** Consider automatic location clearing after user goes offline
4. **Permissions:** Always ask user permission before accessing geolocation
5. **HTTPS:** Use HTTPS/WSS in production for location data encryption

## Common Issues & Solutions

### Location not updating
- Check that latitude/longitude are valid (-90 to 90, -180 to 180)
- Verify GPS accuracy is within acceptable range
- Ensure browser/app has geolocation permissions

### Nearby users not showing
- Verify radius is in kilometers (default 5 km)
- Both users must have updated locations
- Check database for UserLocation records in Django admin

### WebSocket location broadcast not received
- Ensure WebSocket is connected properly
- Verify both users are connected to the same WebSocket server
- Check browser console for errors

### Reverse geocoding not working
- Verify API key is valid (if using paid service)
- Check rate limits on free services
- Have fallback for when geocoding fails

## Admin Panel

View and manage locations in Django admin:

1. Go to `http://localhost:8000/admin/`
2. Navigate to **Notification > User Locations**
3. View:
   - User and their coordinates
   - Accuracy and altitude information
   - City and country
   - Last update time

## Database Queries

### Find all users in a specific city

```python
from notification.models import UserLocation

users_in_ny = UserLocation.objects.filter(city='New York').select_related('user')
for location in users_in_ny:
    print(f"{location.user.username} - {location.city}")
```

### Get most recently updated locations

```python
recent = UserLocation.objects.order_by('-updated_at')[:10]
```

### Calculate distance between two users

```python
import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers"""
    R = 6371  # Earth radius in km
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

# Example
alice = UserLocation.objects.get(user__username='alice')
bob = UserLocation.objects.get(user__username='bob')

distance = haversine_distance(
    alice.latitude, alice.longitude,
    bob.latitude, bob.longitude
)
print(f"Distance between Alice and Bob: {distance:.2f} km")
```

## Next Steps

🔜 Add location-based notifications (e.g., "User X is nearby!")
🔜 Implement map visualization (Leaflet, Google Maps)
🔜 Add location sharing preferences
🔜 Implement location history tracking
🔜 Add geofencing alerts
🔜 Privacy controls for location visibility

---

**Location Tracker Setup Complete!** 📍
