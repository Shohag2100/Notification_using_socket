# API TESTING GUIDE - STEP BY STEP

## Prerequisites
- Postman installed
- Django server running: `python manage.py runserver`
- OR Daphne with WebSockets: `daphne -b 0.0.0.0 -p 8000 core.asgi:application`

## Step 1: Register First User

**Endpoint:** `POST /api/account/register/`

**Request Body:**
```json
{
    "username": "alice",
    "email": "alice@example.com",
    "password": "Alice@123456",
    "password_confirm": "Alice@123456",
    "first_name": "Alice",
    "last_name": "Smith"
}
```

**Expected Response (201 Created):**
```json
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "username": "alice",
        "email": "alice@example.com",
        "first_name": "Alice",
        "last_name": "Smith",
        "is_online": false,
        "last_seen": "2024-01-01T12:00:00Z",
        "profile": {
            "id": 1,
            "bio": null,
            "avatar": null,
            "phone": null
        }
    }
}
```

## Step 2: Register Second User

**Endpoint:** `POST /api/account/register/`

**Request Body:**
```json
{
    "username": "bob",
    "email": "bob@example.com",
    "password": "Bob@123456",
    "password_confirm": "Bob@123456",
    "first_name": "Bob",
    "last_name": "Jones"
}
```

## Step 3: Login as Alice

**Endpoint:** `POST /api/account/login/`

**Request Body:**
```json
{
    "username": "alice",
    "password": "Alice@123456"
}
```

**Expected Response (200 OK):**
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "username": "alice",
    "email": "alice@example.com"
}
```

**Important:** Copy the `access` token value and set it in Postman:
1. Go to Postman Collections
2. Edit Collection > Variables
3. Set `access_token` = (paste the access token)
4. All subsequent requests will use this token

## Step 4: Get Current User Profile

**Endpoint:** `GET /api/account/users/me/`

**Headers:**
- Authorization: `Bearer <your_access_token>`

**Response (200 OK):**
```json
{
    "id": 1,
    "username": "alice",
    "email": "alice@example.com",
    "first_name": "Alice",
    "last_name": "Smith",
    "is_online": false,
    "last_seen": "2024-01-01T12:00:00Z",
    "profile": {
        "id": 1,
        "user": {...},
        "bio": null,
        "avatar": null,
        "phone": null
    }
}
```

## Step 5: Start User Session

**Endpoint:** `POST /api/notification/sessions/start_session/`

**Request Body:**
```json
{
    "session_id": "alice_session_123"
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "alice"
    },
    "session_id": "alice_session_123",
    "ip_address": "127.0.0.1",
    "user_agent": "PostmanRuntime/7.32.3",
    "connected_at": "2024-01-01T12:00:00Z",
    "disconnected_at": null,
    "is_active": true
}
```

**Note:** This marks Alice as `is_online = true`

## Step 6: Login as Bob (New Authorization)

In Postman, use a new request or create a different environment for Bob:

**Endpoint:** `POST /api/account/login/`

**Request Body:**
```json
{
    "username": "bob",
    "password": "Bob@123456"
}
```

**Copy Bob's access token**

## Step 7: Send Message from Alice to Bob

**Endpoint:** `POST /api/notification/messages/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Request Body:**
```json
{
    "receiver": 2,
    "content": "Hi Bob! How are you doing?"
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "sender": {
        "id": 1,
        "username": "alice",
        "email": "alice@example.com"
    },
    "receiver": {
        "id": 2,
        "username": "bob",
        "email": "bob@example.com"
    },
    "content": "Hi Bob! How are you doing?",
    "is_read": false,
    "created_at": "2024-01-01T12:05:00Z",
    "read_at": null
}
```

## Step 8: Check Bob's Unread Messages

**Endpoint:** `GET /api/notification/messages/unread/`

**Headers:**
- Authorization: `Bearer <bob_access_token>`

**Response (200 OK):**
```json
{
    "count": 1,
    "messages": [
        {
            "id": 1,
            "sender": {
                "id": 1,
                "username": "alice",
                "email": "alice@example.com"
            },
            "receiver": {
                "id": 2,
                "username": "bob",
                "email": "bob@example.com"
            },
            "content": "Hi Bob! How are you doing?",
            "is_read": false,
            "created_at": "2024-01-01T12:05:00Z",
            "read_at": null
        }
    ]
}
```

## Step 9: Check Bob's Notifications

**Endpoint:** `GET /api/notification/notifications/`

**Headers:**
- Authorization: `Bearer <bob_access_token>`

**Response (200 OK):**
```json
[
    {
        "id": 1,
        "user": {
            "id": 2,
            "username": "bob",
            "email": "bob@example.com"
        },
        "sender": {
            "id": 1,
            "username": "alice",
            "email": "alice@example.com"
        },
        "notification_type": "message",
        "title": "New message from alice",
        "message": "Hi Bob! How are you doing?",
        "is_read": false,
        "data": {
            "message_id": 1
        },
        "created_at": "2024-01-01T12:05:00Z",
        "read_at": null
    }
]
```

**Automatic Notification Created:** When Alice sends a message, a notification is automatically created for Bob!

## Step 10: Mark Message as Read (Bob)

**Endpoint:** `POST /api/notification/messages/1/mark_as_read/`

**Headers:**
- Authorization: `Bearer <bob_access_token>`

**Response (200 OK):**
```json
{
    "id": 1,
    "sender": {...},
    "receiver": {...},
    "content": "Hi Bob! How are you doing?",
    "is_read": true,
    "created_at": "2024-01-01T12:05:00Z",
    "read_at": "2024-01-01T12:10:00Z"
}
```

## Step 11: Get Conversation Between Alice and Bob

**Endpoint:** `GET /api/notification/messages/conversation/?user_id=2`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Response (200 OK):**
```json
[
    {
        "id": 1,
        "sender": {
            "id": 1,
            "username": "alice"
        },
        "receiver": {
            "id": 2,
            "username": "bob"
        },
        "content": "Hi Bob! How are you doing?",
        "is_read": true,
        "created_at": "2024-01-01T12:05:00Z",
        "read_at": "2024-01-01T12:10:00Z"
    }
]
```

## Step 12: List All Users and Check Online Status

**Endpoint:** `GET /api/account/users/online_users/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Response (200 OK):**
```json
[
    {
        "id": 1,
        "username": "alice",
        "email": "alice@example.com",
        "is_online": true,
        "last_seen": "2024-01-01T12:00:00Z"
    }
]
```

## Step 13: Check if Bob is Offline for 5+ Hours

**Endpoint:** `GET /api/account/users/2/is_offline_long/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Response (200 OK):**
```json
{
    "user_id": 2,
    "username": "bob",
    "is_online": false,
    "last_seen": "2024-01-01T08:00:00Z",
    "is_offline_5_hours": true
}
```

## Step 14: End Session (Bob Goes Offline)

**Endpoint:** `POST /api/notification/sessions/end_session/`

**Headers:**
- Authorization: `Bearer <bob_access_token>`

**Request Body:**
```json
{
    "session_id": "bob_session_456"
}
```

**Response (200 OK):**
```json
{
    "id": 2,
    "user": {...},
    "session_id": "bob_session_456",
    "ip_address": "127.0.0.1",
    "connected_at": "2024-01-01T12:00:00Z",
    "disconnected_at": "2024-01-01T12:15:00Z",
    "is_active": false
}
```

**Note:** Bob's `is_online` is now `false`

## Step 15: Mark Notification as Read

**Endpoint:** `POST /api/notification/notifications/1/mark_as_read/`

**Headers:**
- Authorization: `Bearer <bob_access_token>`

**Response (200 OK):**
```json
{
    "id": 1,
    "notification_type": "message",
    "is_read": true,
    "read_at": "2024-01-01T12:20:00Z"
}
```

## Step 16: Get Unread Notifications

**Endpoint:** `GET /api/notification/notifications/unread/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Response (200 OK):**
```json
{
    "count": 0,
    "notifications": []
}
```

## Step 17: Mark All Notifications as Read

**Endpoint:** `POST /api/notification/notifications/mark_all_as_read/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Response (200 OK):**
```json
{
    "message": "0 notifications marked as read",
    "count": 0
}
```

## Step 18: Change Password

**Endpoint:** `POST /api/account/users/change_password/`

**Headers:**
- Authorization: `Bearer <alice_access_token>`

**Request Body:**
```json
{
    "old_password": "Alice@123456",
    "new_password": "NewPassword@789",
    "new_password_confirm": "NewPassword@789"
}
```

**Response (200 OK):**
```json
{
    "message": "Password changed successfully"
}
```

## WebSocket Testing (Real-time Features)

### Prerequisites
- Use `daphne` instead of `runserver`
- Postman Web version or use JavaScript/WebSocket client

### Connect to WebSocket
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

socket.onopen = (event) => {
    console.log('Connected to WebSocket');
};

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};

socket.onerror = (event) => {
    console.error('WebSocket Error:', event);
};

socket.onclose = (event) => {
    console.log('WebSocket closed');
};
```

### Send Real-time Message
```javascript
socket.send(JSON.stringify({
    type: 'send_message',
    receiver_id: 2,
    content: 'Real-time message via WebSocket!'
}));
```

### Receive Notifications
```javascript
// You'll receive messages in socket.onmessage()
{
    "type": "new_message",
    "message_id": 2,
    "sender_id": 1,
    "sender_username": "alice",
    "content": "Real-time message via WebSocket!",
    "timestamp": "2024-01-01T12:30:00Z"
}
```

### Receive User Status Changes
```javascript
{
    "type": "user_status",
    "user_id": 1,
    "username": "alice",
    "is_online": true,
    "timestamp": "2024-01-01T12:30:00Z"
}
```

## Offline Reminder (5+ Hours)

### How It Works
1. Celery beat runs every hour
2. Checks for users offline for 5+ hours
3. Creates notification automatically
4. Sends WebSocket push if user connected

### Test Manually
```bash
# In Django Shell
python manage.py shell

from notification.tasks import check_offline_users
check_offline_users()  # Runs the check immediately
```

## Error Handling Examples

### Missing Authorization Header
```json
{
    "detail": "Authentication credentials were not provided."
}
```

### Invalid Token
```json
{
    "detail": "Given token not valid for any token type"
}
```

### User Not Found
```json
{
    "detail": "Not found."
}
```

### Validation Error
```json
{
    "password": ["This field may not be blank."]
}
```

## Tips for Testing

1. **Use Postman Collections:** Import `Postman_Collection.json` for pre-made requests
2. **Save Variables:** Store tokens in Postman variables for easy reuse
3. **Use Environments:** Create environments for different users
4. **Monitor Requests:** Check Console tab in Postman for details
5. **Test Order:** Follow the sequence above for best results
6. **Check Database:** Use Django admin to verify data
7. **Read Errors:** Carefully read error messages for debugging

## Common Issues & Solutions

### "Receiver not found" error
- Make sure user ID exists
- Check user is created before sending message

### "User cannot mark other messages as read"
- Only the receiver can mark a message as read
- Use the receiver's token

### WebSocket connection fails
- Make sure using `daphne` not `runserver`
- Check URL is `ws://` not `http://`
- Verify port is 8000

### Offline reminder not working
- Celery worker must be running
- Check Celery beat schedule in settings
- Make sure user is offline for 5+ hours

## Next Steps

✅ All endpoints tested manually
🔜 Integrate with frontend (React/Vue/Flutter)
🔜 Add email notifications
🔜 Deploy to production
🔜 Set up Redis for production
🔜 Configure SSL/HTTPS

---

**You've successfully tested the entire Notification API!** 🎉
