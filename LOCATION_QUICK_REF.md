# Location Tracker - Quick Reference

## Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/notification/locations/update_location/` | Update user's current location |
| GET | `/api/notification/locations/my_location/` | Get your current location |
| GET | `/api/notification/locations/nearby_users/?radius=5` | Find users within radius (km) |
| GET | `/api/notification/locations/user_location/?user_id=2` | Get specific user's location |

## Quick Postman Test

### 1. Update Your Location
```
POST http://localhost:8000/api/notification/locations/update_location/

Headers:
Authorization: Bearer <your_token>
Content-Type: application/json

Body:
{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "accuracy": 10,
    "altitude": 150,
    "address": "New York City",
    "city": "New York",
    "country": "United States"
}
```

### 2. Get Your Location
```
GET http://localhost:8000/api/notification/locations/my_location/

Headers:
Authorization: Bearer <your_token>
```

### 3. Find Nearby Users (5 km)
```
GET http://localhost:8000/api/notification/locations/nearby_users/?radius=5

Headers:
Authorization: Bearer <your_token>
```

### 4. Get Another User's Location
```
GET http://localhost:8000/api/notification/locations/user_location/?user_id=2

Headers:
Authorization: Bearer <your_token>
```

## WebSocket Location Update

```javascript
// Send location via WebSocket
socket.send(JSON.stringify({
    type: 'update_location',
    latitude: 40.7128,
    longitude: -74.0060,
    accuracy: 10,
    altitude: 150,
    address: 'New York City',
    city: 'New York',
    country: 'United States'
}));

// Receive confirmation
// {
//   "type": "location_updated",
//   "latitude": 40.7128,
//   "longitude": -74.0060,
//   "city": "New York",
//   "country": "United States",
//   "status": "success"
// }

// Receive broadcast when other users update
// {
//   "type": "user_location_updated",
//   "user_id": 2,
//   "username": "bob",
//   "latitude": 40.7138,
//   "longitude": -74.0065,
//   "city": "New York",
//   "country": "United States",
//   "timestamp": "2024-01-01T12:28:00Z"
// }
```

## Coordinate Validation

- **Latitude:** -90 to 90 (North/South)
- **Longitude:** -180 to 180 (East/West)
- **Accuracy:** GPS accuracy in meters (optional)
- **Altitude:** Elevation in meters (optional)

## Nearby Users Algorithm

Uses simple distance calculation based on latitude/longitude bounding box:
- Default radius: 5 km
- Approximation: 1 degree ≈ 111 km
- Excludes your own location

## Use Cases

✅ Find nearby friends
✅ Location-based messaging
✅ Proximity alerts
✅ Meetup coordination
✅ Real-time location sharing

## Security Notes

- Location is user-specific (OneToOne with User model)
- Each user can only update their own location
- Can view other users' locations (public feature)
- Consider adding privacy settings in production

---

**See LOCATION_TRACKER_GUIDE.md for detailed documentation**
