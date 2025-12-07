# START HERE - POSTMAN TESTING INSTRUCTIONS

## ⚡ Quick Start (2 Minutes)

### Step 1: Start the Server
```bash
cd /home/shohag/Desktop/Notifications_ws
source env/bin/activate
python manage.py runserver
```

Server will run at: `http://localhost:8000`

### Step 2: Import Postman Collection
1. Open Postman
2. Click **Import** (top-left corner)
3. Select **Postman_Collection.json** from this folder
4. Click **Import**

### Step 3: Test Your First Endpoint

1. In Postman, click on **Authentication** folder
2. Select **Register User**
3. Change username from "john_doe" to "testuser1"
4. Click **Send**
5. You should see a `201 Created` response ✅

### Step 4: Create Second User
1. Register another user "testuser2" (same steps as above)

### Step 5: Login and Get Token
1. Click **Authentication** → **Login**
2. Use username "testuser1", password "secure_password_123"
3. Click **Send**
4. Copy the `access` token value
5. In Postman top menu: **Collections** → **Notifications** → **Variables**
6. Paste token into `access_token` value
7. Click **Save**

### Step 6: Send a Message
1. Click **Messaging** → **Send Message**
2. Change `"receiver": 2` if needed (use testuser2's ID)
3. Click **Send**
4. You should see message created ✅

### Step 7: Check Notifications
1. Login as testuser2
2. Get their access token
3. Update the access_token variable
4. Click **Notifications** → **Get All Notifications**
5. You should see the notification from testuser1 ✅

## 📋 Full Testing Sequence

Follow the exact sequence in **API_TESTING_GUIDE.md** for complete testing.

## 🎯 Key Endpoints to Test

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/account/register/` | POST | Create user account |
| `/api/account/login/` | POST | Get JWT token |
| `/api/account/users/me/` | GET | Get current user |
| `/api/notification/messages/` | POST | Send message |
| `/api/notification/messages/unread/` | GET | Get unread messages |
| `/api/notification/notifications/` | GET | Get notifications |

## ⚠️ Common Issues & Solutions

### Issue: "Cannot connect to server"
**Solution:** Make sure server is running with `python manage.py runserver`

### Issue: "Authentication failed"
**Solution:** 
1. Make sure you're using correct username/password
2. Check that access_token is set in Postman variables
3. Verify token format: `Bearer <token>`

### Issue: "User not found"
**Solution:** Make sure both users are created before sending messages

### Issue: 404 Not Found
**Solution:** 
1. Check endpoint URL is correct
2. Verify Django is serving on `http://localhost:8000`
3. Check you have the trailing slash `/` at end of URL

## 📖 Documentation Files

Read in this order:
1. **THIS FILE** (you're here!)
2. **QUICK_START.md** - 5-minute overview
3. **API_TESTING_GUIDE.md** - Detailed step-by-step guide
4. **README.md** - Complete API reference

## 🔒 Django Admin Panel

**URL:** `http://localhost:8000/admin/`

Login with your superuser account to:
- View all users
- See messages
- Check notifications
- Monitor sessions

## 🔄 Full Testing Workflow

```
1. Register User 1 → Register User 2
   ↓
2. Login User 1 → Get Token
   ↓
3. Start Session User 1 (go online)
   ↓
4. Send Message User 1 → User 2
   ↓
5. Check Notification User 2
   ↓
6. Mark Message as Read
   ↓
7. Get Conversation between users
   ↓
8. Check Online Users
   ↓
✅ SUCCESS!
```

## 💡 Pro Tips

1. **Use Environments:** Create different Postman environments for each user
2. **Save Tokens:** Save user tokens in variables for quick switching
3. **Monitor Network:** Open Postman Console to see request/response details
4. **Test Sequentially:** Follow the API_TESTING_GUIDE.md order
5. **Check Database:** Use Django admin to verify data persistence

## 🎓 Understanding the Flow

### User Registration Flow
```
POST /api/account/register/
↓
User created in database
↓
UserProfile auto-created
↓
User marked as offline (is_online=false)
```

### Message Sending Flow
```
POST /api/notification/messages/
↓
Message saved to database
↓
Notification auto-created for receiver
↓
WebSocket notification sent (if receiver online)
```

### Offline Reminder Flow
```
Celery Beat checks every hour
↓
Finds users offline for 5+ hours
↓
Creates offline_reminder notification
↓
Sends WebSocket push (if online later)
```

## ✅ What You're Testing

- ✅ User Authentication (JWT)
- ✅ Message System (Send/Receive)
- ✅ Notifications (Create/Read)
- ✅ User Status (Online/Offline)
- ✅ Sessions (Track logins)
- ✅ Real-time Updates (WebSocket ready)

## 🚀 Next: WebSocket Testing

Once REST API testing is complete, test WebSocket:

Use any WebSocket client:
- Postman Web (beta)
- JavaScript WebSocket API
- Browser console

```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');
socket.onmessage = (e) => console.log(JSON.parse(e.data));
```

## 📞 Need Help?

1. Check the error message carefully
2. Look in **API_TESTING_GUIDE.md** for similar issue
3. Verify endpoint URL matches Postman collection
4. Check Django server console for backend errors
5. Read README.md for complete documentation

## 🎉 You're Ready!

1. Server running? ✅
2. Postman collection imported? ✅
3. First test passed? ✅

**Start with Register User endpoint!**

---

**Happy Testing! Let me know if you have any questions.** 🚀
