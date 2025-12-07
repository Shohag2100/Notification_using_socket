# SYSTEM ARCHITECTURE

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          POSTMAN / CLIENT                        │
└────────────┬──────────────────────────────────────────────────────┘
             │
             ├─── REST API Calls (HTTP)
             │
             └─── WebSocket Connection (WS)
                       │
        ┌──────────────┴──────────────┐
        │                             │
        ▼                             ▼
   ┌─────────────┐          ┌──────────────────┐
   │   Django    │          │    WebSocket     │
   │ REST API    │          │    (Daphne)      │
   │ (WSGI)      │          │                  │
   └─────┬───────┘          └────────┬─────────┘
         │                           │
         └───────────┬───────────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │  Django Application  │
          │                      │
          │  ┌────────────────┐  │
          │  │ account app    │  │  - User model
          │  │ - Auth         │  │  - JWT tokens
          │  │ - Profiles     │  │  - User status
          │  └────────────────┘  │
          │                      │
          │  ┌────────────────┐  │
          │  │notification app│  │  - Messages
          │  │ - Messages     │  │  - Notifications
          │  │ - Notifications│  │  - Sessions
          │  │ - Sessions     │  │  - WebSocket
          │  └────────────────┘  │
          │                      │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │   SQLite Database    │
          │                      │
          │  - Users            │
          │  - Messages         │
          │  - Notifications    │
          │  - Sessions         │
          └──────────────────────┘

    ┌─────────────────────────────┐
    │  Celery (Optional)          │
    │  - Task Queue               │
    │  - Offline Reminder Check   │
    │  - Notification Delivery    │
    └─────────────────────────────┘
```

## Request/Response Flow

### 1. User Registration Flow
```
┌─────────────┐
│   Postman   │
└──────┬──────┘
       │
       │ POST /api/account/register/
       ▼
┌─────────────────────────────────┐
│  RegisterView (account/views.py)│
└──────┬──────────────────────────┘
       │
       │ Create User
       ▼
┌─────────────────────────────────┐
│   User Model                    │
│   - Save to database            │
└──────┬──────────────────────────┘
       │
       │ Auto-Create Profile
       ▼
┌─────────────────────────────────┐
│   UserProfile Model             │
│   - Save to database            │
└──────┬──────────────────────────┘
       │
       │ Return User Data
       ▼
┌─────────────┐
│   Postman   │ ← 201 Created
└─────────────┘
```

### 2. Message Sending Flow
```
┌─────────────┐
│   Postman   │
└──────┬──────┘
       │
       │ POST /api/notification/messages/
       ├─ Header: Authorization: Bearer <token>
       │ Body: receiver, content
       │
       ▼
┌─────────────────────────────────┐
│  MessageViewSet.perform_create() │
└──────┬──────────────────────────┘
       │
       ├─ Create Message Object
       │
       ├─────────────────────────────┐
       │                             │
       ▼                             ▼
┌────────────────────┐    ┌──────────────────┐
│  Message Model     │    │ Notification     │
│  - Save to DB      │    │ - Auto-created   │
└────────────────────┘    │ - For receiver   │
       │                  └──────────┬───────┘
       │                             │
       │  WebSocket Broadcast        │
       └──────────────┬──────────────┘
                      │
                      ▼
          ┌────────────────────────┐
          │ Channel Layer          │
          │ (Broadcasts to group)  │
          └────────────┬───────────┘
                       │
                       ▼
          ┌────────────────────────┐
          │ Receiver's WebSocket   │
          │ Connection (if online) │
          └────────────────────────┘
```

### 3. WebSocket Connection Flow
```
┌─────────────┐
│   Browser   │
│ WebSocket   │
│  Client     │
└──────┬──────┘
       │
       │ ws://localhost:8000/ws/notifications/
       │ (with JWT auth)
       │
       ▼
┌──────────────────────────────────┐
│ AuthMiddlewareStack              │
│ - Authenticate user from token   │
└──────┬───────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│ NotificationConsumer             │
│ (notification/consumers.py)      │
│                                  │
│ ├─ connect()                     │
│ ├─ receive()                     │
│ ├─ disconnect()                  │
│ └─ message handlers              │
│    ├─ new_message                │
│    ├─ offline_reminder           │
│    └─ user_status_changed        │
└──────┬───────────────────────────┘
       │
       ├─ Join Channel Group
       │
       └─ Ready to Receive Messages
```

## Database Schema

```
┌─────────────────────────────────┐
│        User (Custom)            │
├─────────────────────────────────┤
│ id (PK)                         │
│ username (Unique)               │
│ email (Unique)                  │
│ password (Hashed)               │
│ is_online (Boolean)             │
│ last_seen (DateTime)            │
│ first_name, last_name           │
│ created_at, updated_at          │
└─────────────────────────────────┘
           │
           │ OneToOne
           ▼
┌─────────────────────────────────┐
│      UserProfile                │
├─────────────────────────────────┤
│ id (PK)                         │
│ user_id (FK) - OneToOne         │
│ bio (Text)                      │
│ avatar (Image)                  │
│ phone (CharField)               │
└─────────────────────────────────┘


┌─────────────────────────────────┐
│       Message                   │
├─────────────────────────────────┤
│ id (PK)                         │
│ sender_id (FK) → User           │
│ receiver_id (FK) → User         │
│ content (Text)                  │
│ is_read (Boolean)               │
│ created_at, read_at             │
└─────────────────────────────────┘


┌─────────────────────────────────┐
│      Notification               │
├─────────────────────────────────┤
│ id (PK)                         │
│ user_id (FK) → User (recipient) │
│ sender_id (FK) → User (optional)│
│ notification_type (Choice)      │
│   - message                     │
│   - offline_reminder            │
│   - online                      │
│ title (CharField)               │
│ message (TextField)             │
│ is_read (Boolean)               │
│ data (JSONField)                │
│ created_at, read_at             │
└─────────────────────────────────┘


┌─────────────────────────────────┐
│      UserSession                │
├─────────────────────────────────┤
│ id (PK)                         │
│ user_id (FK) → User             │
│ session_id (Unique)             │
│ ip_address (GenericIPAddress)   │
│ user_agent (TextField)          │
│ connected_at (DateTime)         │
│ disconnected_at (DateTime)      │
│ is_active (Boolean)             │
└─────────────────────────────────┘
```

## API Endpoint Hierarchy

```
/api/
├── account/
│   ├── register/                        [POST] - Register user
│   ├── login/                           [POST] - Get JWT token
│   ├── token/refresh/                   [POST] - Refresh token
│   │
│   ├── users/                           [GET]  - List all users
│   │   ├── me/                          [GET]  - Get current user
│   │   ├── online_users/                [GET]  - List online users
│   │   ├── {id}/is_offline_long/        [GET]  - Check offline status
│   │   └── change_password/             [POST] - Change password
│   │
│   └── profiles/                        [GET]  - List profiles
│       ├── my_profile/                  [GET]  - Get my profile
│       └── update_profile/              [PUT/PATCH] - Update profile
│
└── notification/
    ├── messages/                        [GET/POST]
    │   ├── unread/                      [GET]  - Get unread messages
    │   ├── conversation/                [GET]  - Get chat history
    │   └── {id}/mark_as_read/           [POST] - Mark message read
    │
    ├── notifications/                   [GET]
    │   ├── unread/                      [GET]  - Get unread
    │   ├── {id}/mark_as_read/           [POST] - Mark as read
    │   └── mark_all_as_read/            [POST] - Mark all read
    │
    └── sessions/                        [GET/POST]
        ├── start_session/               [POST] - Start session
        └── end_session/                 [POST] - End session
```

## WebSocket Message Types

```
┌─────────────────────────────────┐
│   Incoming (Client → Server)    │
├─────────────────────────────────┤
│ {type: 'ping'}                  │
│ {type: 'send_message', ...}     │
│ {type: 'get_unread'}            │
└─────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Processing (Server)           │
│   - Validate message            │
│   - Save to database            │
│   - Create notification         │
│   - Broadcast to recipients     │
└─────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Outgoing (Server → Client)    │
├─────────────────────────────────┤
│ {type: 'pong'}                  │
│ {type: 'new_message', ...}      │
│ {type: 'new_notification', ...} │
│ {type: 'user_status', ...}      │
│ {type: 'offline_reminder', ...} │
│ {type: 'unread_count', ...}     │
└─────────────────────────────────┘
```

## Authentication Flow (JWT)

```
┌─────────────┐
│   User      │
│  Enters     │
│  Credentials│
└──────┬──────┘
       │
       │ POST /api/account/login/
       │ {username, password}
       │
       ▼
┌──────────────────────────────────┐
│  Django Authentication System    │
│  - Check username exists         │
│  - Verify password hash          │
└──────┬───────────────────────────┘
       │
       │ User Valid
       ▼
┌──────────────────────────────────┐
│  JWT Token Generation            │
│  - Generate access token         │
│  - Generate refresh token        │
│  - Add custom claims             │
└──────┬───────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│  Return Tokens                   │
│  {                               │
│    "access": "eyJ0eXAi...",      │
│    "refresh": "eyJ0eXAi...",     │
│    "username": "john_doe",       │
│    "email": "john@example.com"   │
│  }                               │
└──────┬───────────────────────────┘
       │
       ▼
┌─────────────┐
│  Postman /  │ ← Token stored for future requests
│  Client     │
└─────────────┘

┌──────────────────────────────────┐
│  Future Request with Token       │
│  GET /api/account/users/me/      │
│  Authorization: Bearer <token>   │
└──────┬───────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│  Token Validation                │
│  - Decode JWT                    │
│  - Verify signature              │
│  - Check expiration              │
│  - Extract user info             │
└──────┬───────────────────────────┘
       │
       │ Valid
       ▼
┌──────────────────────────────────┐
│  Process Request                 │
│  - Attach user to request        │
│  - Process endpoint              │
│  - Return data                   │
└──────────────────────────────────┘
```

## Offline Reminder Process (Celery)

```
┌─────────────────────────────────┐
│  Celery Beat Schedule           │
│  (Runs every hour)              │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  check_offline_users() Task     │
│  (notification/tasks.py)        │
└──────┬──────────────────────────┘
       │
       ├─ Query: is_online=False
       ├─        last_seen < now - 5 hours
       │
       ▼
┌─────────────────────────────────┐
│  Found Offline Users            │
└──────┬──────────────────────────┘
       │
       │ For Each User:
       │
       ├─ Check if notification
       │  already exists in last hour
       │
       ├─ If not, Create:
       │  ├─ Notification object
       │  └─ Broadcast via WebSocket
       │
       ▼
┌─────────────────────────────────┐
│  User Receives Notification     │
│  - Via database query           │
│  - Via WebSocket (if online)    │
└─────────────────────────────────┘
```

## Component Interaction Diagram

```
                    ┌──────────────┐
                    │   Postman    │
                    │   (Testing)  │
                    └───────┬──────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
    ┌────────┐         ┌─────────┐        ┌──────────┐
    │Account │         │Message  │        │WebSocket │
    │  App   │         │  API    │        │Consumer  │
    └────┬───┘         └────┬────┘        └────┬─────┘
         │                  │                   │
         │ Authentication   │ CRUD              │ Real-time
         │                  │                   │
         ├──────────────────┼───────────────────┤
         │                  │                   │
         └──────────────────┼───────────────────┘
                            │
                            ▼
                    ┌───────────────┐
                    │  Django ORM   │
                    │ (Models)      │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │  SQLite DB    │
                    └───────────────┘
```

---

**This architecture ensures:**
- ✅ Secure JWT authentication
- ✅ Real-time WebSocket communication
- ✅ Scalable message handling
- ✅ Automatic offline reminders
- ✅ Session tracking
- ✅ RESTful API design
