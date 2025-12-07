# QUICK START GUIDE

## Project Overview

This is a complete Django backend notification system with:
- ✅ JWT Authentication (account app)
- ✅ Real-time WebSocket Notifications (notification app)  
- ✅ Message System with Unread Tracking
- ✅ Offline Reminder (5+ hours with Celery)
- ✅ User Online/Offline Status
- ✅ RESTful APIs for Postman testing

## Project Structure

```
Notifications_ws/
├── core/                    # Main Django project
│   ├── settings.py         # Settings with JWT, Channels, CORS
│   ├── urls.py            # Main URL routing
│   ├── asgi.py            # WebSocket configuration
│   ├── celery.py          # Celery task scheduler
│   └── wsgi.py            # WSGI configuration
│
├── account/               # User Authentication App
│   ├── models.py          # User and UserProfile
│   ├── views.py           # Auth endpoints
│   ├── serializers.py     # JWT serializers
│   ├── urls.py            # Auth routes
│   └── admin.py           # Django admin
│
├── notification/          # Real-time Notifications App
│   ├── models.py          # Message, Notification, UserSession
│   ├── views.py           # Message/Notification endpoints
│   ├── serializers.py     # DRF serializers
│   ├── consumers.py       # WebSocket consumer
│   ├── routing.py         # WebSocket routes
│   ├── tasks.py           # Celery tasks
│   ├── urls.py            # API routes
│   └── admin.py           # Django admin
│
├── requirements.txt       # Python dependencies
├── README.md             # Full API documentation
├── Postman_Collection.json # Postman API collection
├── startup.sh            # Quick start script
├── test_api.sh          # API testing script
├── .env.example         # Environment variables template
└── db.sqlite3           # SQLite database (auto-created)
```

## Quick Start (5 minutes)

### 1. Setup Environment
```bash
cd /home/shohag/Desktop/Notifications_ws
source env/bin/activate
```

### 2. Run Migrations
```bash
python manage.py migrate
```

### 3. Create Superuser
```bash
python manage.py createsuperuser
# Or use startup.sh which creates admin/admin123
bash startup.sh
```

### 4. Start Server (Choose One)

**Option A: REST API Only (WSGI)**
```bash
python manage.py runserver
# Access: http://localhost:8000
```

**Option B: With WebSocket Support (ASGI - Recommended)**
```bash
daphne -b 0.0.0.0 -p 8000 core.asgi:application
# Access: ws://localhost:8000/ws/notifications/
```

### 5. Test in Postman

1. Open Postman
2. Import `Postman_Collection.json`
3. Register a user via `/api/account/register/`
4. Login via `/api/account/login/` 
5. Copy the `access` token
6. Set token in Postman: `{{access_token}}`
7. Test all endpoints

## API Endpoints Summary

### Authentication
- `POST /api/account/register/` - Register new user
- `POST /api/account/login/` - Get JWT tokens
- `POST /api/account/token/refresh/` - Refresh access token

### Users
- `GET /api/account/users/me/` - Get current user
- `GET /api/account/users/online_users/` - List online users
- `GET /api/account/users/{id}/is_offline_long/` - Check if offline 5+ hours
- `POST /api/account/users/change_password/` - Change password

### Messages
- `POST /api/notification/messages/` - Send message
- `GET /api/notification/messages/` - List messages
- `GET /api/notification/messages/unread/` - Get unread messages
- `POST /api/notification/messages/{id}/mark_as_read/` - Mark as read
- `GET /api/notification/messages/conversation/?user_id=X` - Get conversation

### Notifications
- `GET /api/notification/notifications/` - List all notifications
- `GET /api/notification/notifications/unread/` - Get unread notifications
- `POST /api/notification/notifications/{id}/mark_as_read/` - Mark as read
- `POST /api/notification/notifications/mark_all_as_read/` - Mark all as read

### Sessions
- `POST /api/notification/sessions/start_session/` - Start session
- `POST /api/notification/sessions/end_session/` - End session

## WebSocket Usage

### Connect
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

socket.onopen = () => {
    console.log('Connected');
};

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};
```

### Send Message (Real-time)
```javascript
socket.send(JSON.stringify({
    type: 'send_message',
    receiver_id: 2,
    content: 'Hello!'
}));
```

### Receive Notifications
- New message notification
- Offline reminder (5+ hours)
- User status changes (online/offline)

## Key Features Explained

### 1. JWT Authentication
- Custom User model with `is_online` and `last_seen` fields
- 24-hour access tokens
- 7-day refresh tokens
- Token refresh endpoint

### 2. Real-time WebSocket
- Django Channels for WebSocket support
- Real-time message delivery
- User status broadcast
- Offline reminder push

### 3. Offline Reminder
- Celery task checks every hour
- Notifies users offline for 5+ hours
- Prevents duplicate notifications
- Works with WebSocket push

### 4. Message System
- Sender/receiver tracking
- Unread status
- Read timestamp
- Conversation history
- Notification on new message

### 5. User Sessions
- Track multiple user sessions
- IP address and User-Agent logging
- Session start/end tracking
- Automatic offline when all sessions end

## Testing Workflow

### 1. Create Two Users
```bash
# User 1
Register: user1, user1@example.com, password123

# User 2  
Register: user2, user2@example.com, password123
```

### 2. Test Messages
```bash
# Login as User 1, send message to User 2
POST /api/notification/messages/
{
    "receiver": 2,
    "content": "Hi User 2!"
}

# Login as User 2, check unread
GET /api/notification/messages/unread/

# See notification created
GET /api/notification/notifications/unread/
```

### 3. Test WebSocket
```javascript
// Connect as User 1
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

// Send message in real-time
socket.send(JSON.stringify({
    type: 'send_message',
    receiver_id: 2,
    content: 'Real-time message!'
}));

// User 2 receives notification immediately if connected
```

### 4. Test Offline Reminder
```bash
# Simulate offline by disconnecting session
# Wait 1+ hour
# Celery beat will send notification automatically

# Or manually trigger: python manage.py shell
from notification.tasks import check_offline_users
check_offline_users()
```

## Admin Panel

Access at: `http://localhost:8000/admin/`

Manage:
- Users and profiles
- Messages
- Notifications
- User sessions

## Database Schema

### User Model
- id, username, email
- is_online (boolean)
- last_seen (datetime)
- created_at, updated_at

### Message Model
- sender, receiver (FK to User)
- content
- is_read, read_at

### Notification Model
- user (recipient)
- sender
- notification_type (message/offline_reminder/online)
- title, message
- is_read, data (JSON)

### UserSession Model
- user
- session_id, ip_address, user_agent
- connected_at, disconnected_at, is_active

## Environment Variables

Copy `.env.example` to `.env` and customize:
```bash
cp .env.example .env
```

Settings:
- DEBUG (True/False)
- ALLOWED_HOSTS
- CORS origins
- JWT expiration
- Celery broker URL
- Redis URL

## For Production

1. **Use Redis for Channels**
   ```python
   # In settings.py, uncomment Redis CHANNEL_LAYERS
   ```

2. **Use PostgreSQL**
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'notifications_db',
       }
   }
   ```

3. **Use Gunicorn + Nginx**
   ```bash
   pip install gunicorn
   gunicorn core.wsgi:application
   ```

4. **Use Daphne for WebSockets**
   ```bash
   daphne core.asgi:application
   ```

5. **Use Supervisor/Systemd for Celery**
   ```bash
   celery -A core worker -l info
   celery -A core beat -l info
   ```

## Troubleshooting

### Port 8000 already in use
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>
```

### WebSocket connection fails
- Make sure using `daphne` not `runserver`
- Check ASGI_APPLICATION is set correctly
- Verify WebSocket URL is `ws://` not `http://`

### Celery tasks not running
- Make sure Redis is running
- Start Celery worker: `celery -A core worker`
- Start Celery beat: `celery -A core beat`

### Database locked
```bash
# Reset database (warning: deletes all data)
rm db.sqlite3
python manage.py migrate
```

## Support Files

- `README.md` - Full API documentation
- `Postman_Collection.json` - Import to Postman
- `startup.sh` - Quick setup script
- `test_api.sh` - Automated API tests
- `.env.example` - Environment template

## Next Steps

1. ✅ Backend is ready for Postman testing
2. 🔜 Can now build frontend (React/Vue/Flutter)
3. 🔜 Deploy to production server
4. 🔜 Add email notifications
5. 🔜 Add SMS notifications

## Contact & Support

For Django issues: https://docs.djangoproject.com/
For Channels: https://channels.readthedocs.io/
For DRF: https://www.django-rest-framework.org/
For JWT: https://django-rest-framework-simplejwt.readthedocs.io/

---

**Ready to test? Open Postman and import `Postman_Collection.json`!** 🚀
