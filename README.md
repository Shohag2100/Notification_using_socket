# Notifications WebSocket Backend API

A Django-based real-time notification system with WebSocket support, JWT authentication, and offline reminders.

## Project Structure

```
core/              # Main project settings and configuration
├── settings.py    # Django settings
├── urls.py        # Main URL routing
├── asgi.py        # ASGI configuration for WebSockets
├── celery.py      # Celery configuration
└── wsgi.py        # WSGI configuration

account/           # User authentication and management
├── models.py      # User and UserProfile models
├── views.py       # Authentication and user views
├── serializers.py # JWT and user serializers
└── urls.py        # Account endpoints

notification/      # Real-time notifications and messaging
├── models.py      # Message, Notification, UserSession models
├── views.py       # Message and notification views
├── serializers.py # Notification serializers
├── consumers.py   # WebSocket consumer for real-time updates
├── routing.py     # WebSocket URL routing
├── tasks.py       # Celery tasks for offline reminders
└── urls.py        # Notification endpoints
```

## Features

### ✅ JWT Authentication
- User registration
- Login with JWT tokens
- Token refresh
- Password change
- Custom user model with online/offline tracking

### 📨 Real-time Messaging
- Send messages between users
- Real-time message notifications via WebSocket
- Mark messages as read
- Unread message count

### 🔔 Notifications
- Real-time push notifications
- Offline reminder (5 hours)
- Notification history
- Mark notifications as read
- Automatic notification cleanup

### 👥 User Management
- User profiles
- Online/offline status tracking
- Session management
- User online status updates via WebSocket

### ⏰ Offline Reminders
- Celery task to check offline users
- Automatic notification when offline for 5+ hours
- Real-time WebSocket push to user if connected later

## Installation

### 1. Clone and Setup Virtual Environment

```bash
cd /home/shohag/Desktop/Notifications_ws
source env/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Apply Migrations

```bash
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
# Using WSGI (for testing REST endpoints)
python manage.py runserver

# Using ASGI (for WebSocket support)
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

### 6. Run Celery Worker (for offline reminders)

```bash
celery -A core worker -l info
```

### 7. Run Celery Beat (for scheduled tasks)

```bash
celery -A core beat -l info
```

## API Endpoints

### Account Authentication

#### Register User
```
POST /api/account/register/
Content-Type: application/json

{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password_123",
    "password_confirm": "secure_password_123",
    "first_name": "John",
    "last_name": "Doe"
}

Response: 201 Created
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "is_online": false,
        "last_seen": "2024-01-01T00:00:00Z"
    }
}
```

#### Login (Get JWT Token)
```
POST /api/account/login/
Content-Type: application/json

{
    "username": "john_doe",
    "password": "secure_password_123"
}

Response: 200 OK
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "username": "john_doe",
    "email": "john@example.com"
}
```

#### Refresh Token
```
POST /api/account/token/refresh/
Content-Type: application/json

{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

Response: 200 OK
{
    "access": "new_access_token..."
}
```

#### Get Current User Profile
```
GET /api/account/users/me/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_online": true,
    "last_seen": "2024-01-01T12:30:00Z",
    "profile": {
        "id": 1,
        "bio": "Software Developer",
        "avatar": null,
        "phone": "+1234567890"
    }
}
```

#### Get All Online Users
```
GET /api/account/users/online_users/
Authorization: Bearer <access_token>

Response: 200 OK
[
    {
        "id": 2,
        "username": "jane_doe",
        "email": "jane@example.com",
        "is_online": true,
        "last_seen": "2024-01-01T12:45:00Z"
    }
]
```

#### Check if User is Offline for 5 Hours
```
GET /api/account/users/{user_id}/is_offline_long/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "user_id": 1,
    "username": "john_doe",
    "is_online": false,
    "last_seen": "2024-01-01T05:00:00Z",
    "is_offline_5_hours": true
}
```

#### Change Password
```
POST /api/account/users/change_password/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "old_password": "old_password_123",
    "new_password": "new_password_456",
    "new_password_confirm": "new_password_456"
}

Response: 200 OK
{
    "message": "Password changed successfully"
}
```

### Messaging

#### Send Message
```
POST /api/notification/messages/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "receiver": 2,
    "content": "Hello! How are you?"
}

Response: 201 Created
{
    "id": 1,
    "sender": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com"
    },
    "receiver": {
        "id": 2,
        "username": "jane_doe",
        "email": "jane@example.com"
    },
    "content": "Hello! How are you?",
    "is_read": false,
    "created_at": "2024-01-01T12:00:00Z",
    "read_at": null
}
```

#### Get Unread Messages
```
GET /api/notification/messages/unread/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "count": 3,
    "messages": [
        {
            "id": 5,
            "sender": {
                "id": 2,
                "username": "jane_doe"
            },
            "content": "Hi there!",
            "is_read": false,
            "created_at": "2024-01-01T11:00:00Z"
        }
    ]
}
```

#### Mark Message as Read
```
POST /api/notification/messages/{message_id}/mark_as_read/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "id": 5,
    "sender": {...},
    "receiver": {...},
    "content": "Hi there!",
    "is_read": true,
    "created_at": "2024-01-01T11:00:00Z",
    "read_at": "2024-01-01T12:30:00Z"
}
```

#### Get Conversation with User
```
GET /api/notification/messages/conversation/?user_id=2
Authorization: Bearer <access_token>

Response: 200 OK
[
    {
        "id": 1,
        "sender": {"id": 1, "username": "john_doe"},
        "receiver": {"id": 2, "username": "jane_doe"},
        "content": "Hello! How are you?",
        "is_read": true,
        "created_at": "2024-01-01T12:00:00Z"
    },
    {
        "id": 5,
        "sender": {"id": 2, "username": "jane_doe"},
        "receiver": {"id": 1, "username": "john_doe"},
        "content": "I'm doing great!",
        "is_read": true,
        "created_at": "2024-01-01T12:05:00Z"
    }
]
```

### Notifications

#### Get All Notifications
```
GET /api/notification/notifications/
Authorization: Bearer <access_token>

Response: 200 OK
[
    {
        "id": 1,
        "user": {"id": 1, "username": "john_doe"},
        "sender": {"id": 2, "username": "jane_doe"},
        "notification_type": "message",
        "title": "New message from jane_doe",
        "message": "Hello! How are you?",
        "is_read": false,
        "data": {"message_id": 5},
        "created_at": "2024-01-01T12:00:00Z",
        "read_at": null
    }
]
```

#### Get Unread Notifications
```
GET /api/notification/notifications/unread/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "count": 2,
    "notifications": [...]
}
```

#### Mark Notification as Read
```
POST /api/notification/notifications/{notification_id}/mark_as_read/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "id": 1,
    "notification_type": "message",
    "is_read": true,
    "read_at": "2024-01-01T12:30:00Z"
}
```

#### Mark All Notifications as Read
```
POST /api/notification/notifications/mark_all_as_read/
Authorization: Bearer <access_token>

Response: 200 OK
{
    "message": "2 notifications marked as read",
    "count": 2
}
```

### User Sessions

#### Start Session
```
POST /api/notification/sessions/start_session/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "session_id": "unique_session_id_123"
}

Response: 201 Created
{
    "id": 1,
    "user": {"id": 1, "username": "john_doe"},
    "session_id": "unique_session_id_123",
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0...",
    "connected_at": "2024-01-01T12:00:00Z",
    "disconnected_at": null,
    "is_active": true
}
```

#### End Session
```
POST /api/notification/sessions/end_session/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "session_id": "unique_session_id_123"
}

Response: 200 OK
{
    "id": 1,
    "is_active": false,
    "disconnected_at": "2024-01-01T12:30:00Z"
}
```

## WebSocket Connection

### Connect to WebSocket
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

socket.onopen = (event) => {
    console.log('Connected to WebSocket');
    // Send ping to keep connection alive
    socket.send(JSON.stringify({type: 'ping'}));
};

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};
```

### WebSocket Message Types

#### Send Message (Real-time)
```javascript
socket.send(JSON.stringify({
    type: 'send_message',
    receiver_id: 2,
    content: 'Hello from WebSocket!'
}));
```

#### Get Unread Count
```javascript
socket.send(JSON.stringify({
    type: 'get_unread'
}));

// Response
{
    type: 'unread_count',
    count: 3
}
```

#### Receive New Message Notification
```javascript
{
    type: 'new_message',
    message_id: 5,
    sender_id: 2,
    sender_username: 'jane_doe',
    content: 'Hi there!',
    timestamp: '2024-01-01T12:00:00Z'
}
```

#### Receive Offline Reminder (5+ hours)
```javascript
{
    type: 'offline_reminder',
    user_id: 1,
    username: 'john_doe',
    message: 'You have been offline for 5 hours',
    timestamp: '2024-01-01T12:00:00Z'
}
```

#### User Status Changed
```javascript
{
    type: 'user_status',
    user_id: 2,
    username: 'jane_doe',
    is_online: true,
    timestamp: '2024-01-01T12:00:00Z'
}
```

## Database Models

### User
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email
- `is_online` - Boolean, tracks online status
- `last_seen` - DateTime, last activity timestamp
- `created_at` - DateTime, account creation
- `updated_at` - DateTime, last update

### UserProfile
- `user` - OneToOne relationship with User
- `bio` - Text field for bio
- `avatar` - Image field
- `phone` - Phone number

### Message
- `sender` - ForeignKey to User
- `receiver` - ForeignKey to User
- `content` - Text content
- `is_read` - Boolean
- `created_at` - DateTime
- `read_at` - DateTime

### Notification
- `user` - ForeignKey to User (recipient)
- `sender` - ForeignKey to User (who triggered notification)
- `notification_type` - Choice field (message, offline_reminder, online)
- `title` - Notification title
- `message` - Notification content
- `is_read` - Boolean
- `data` - JSON field for extra data
- `created_at` - DateTime
- `read_at` - DateTime

### UserSession
- `user` - ForeignKey to User
- `session_id` - Unique session identifier
- `ip_address` - IP address
- `user_agent` - Browser user agent
- `connected_at` - DateTime
- `disconnected_at` - DateTime
- `is_active` - Boolean

## Testing with Postman

1. **Register User**
   - POST http://localhost:8000/api/account/register/

2. **Login**
   - POST http://localhost:8000/api/account/login/
   - Copy the `access` token

3. **Set Authorization**
   - In Postman, set Authorization header: `Bearer <access_token>`

4. **Test Endpoints**
   - All subsequent requests should include the JWT token

5. **Test WebSocket**
   - Use WebSocket client or JavaScript to connect to ws://localhost:8000/ws/notifications/

## Celery Configuration (Optional)

For production use with Redis:

```bash
# Install Redis
pip install redis

# Update settings.py CHANNEL_LAYERS to use Redis
# Uncomment the Redis configuration

# Run Celery worker
celery -A core worker -l info

# Run Celery beat
celery -A core beat -l info
```

## Admin Panel

Access Django admin at: http://localhost:8000/admin/

- Username: (your superuser username)
- Password: (your superuser password)

## Notes

- JWT tokens expire after 24 hours
- Refresh tokens expire after 7 days
- Offline reminder checks run every hour (configurable in celery.py)
- WebSocket uses in-memory channel layer (switch to Redis for production)
- All timestamps are in UTC

## Support

For issues or questions, please refer to Django REST Framework and Channels documentation.
