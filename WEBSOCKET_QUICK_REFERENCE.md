# WebSocket Quick Reference

## WebSocket URL
```
ws://localhost:8000/ws/notifications/
```

This is **NOT** a bash command - it's a connection string used in:
- JavaScript/Web clients
- Postman WebSocket client
- Mobile apps
- etc.

## How to Use WebSocket

### Option 1: JavaScript in Browser Console
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/notifications/');

socket.onopen = () => {
    console.log('Connected!');
};

socket.onmessage = (event) => {
    console.log('Message:', JSON.parse(event.data));
};

// Send a message
socket.send(JSON.stringify({
    type: 'send_message',
    receiver_id: 2,
    content: 'Hello!'
}));
```

### Option 2: Postman WebSocket Testing
1. Create new request
2. Change protocol to WebSocket
3. Enter URL: `ws://localhost:8000/ws/notifications/`
4. Click Connect
5. Send messages in JSON format

### Option 3: Python WebSocket Client
```python
import asyncio
import websockets
import json

async def test_websocket():
    async with websockets.connect('ws://localhost:8000/ws/notifications/') as ws:
        # Send message
        await ws.send(json.dumps({
            'type': 'ping'
        }))
        
        # Receive message
        response = await ws.recv()
        print(response)

asyncio.run(test_websocket())
```

## Message Types (Server ← Client)

```json
{
    "type": "ping"
}

{
    "type": "send_message",
    "receiver_id": 2,
    "content": "Hello!"
}

{
    "type": "get_unread"
}
```

## Message Types (Server → Client)

```json
{
    "type": "pong",
    "timestamp": "2024-01-01T12:00:00Z"
}

{
    "type": "new_message",
    "message_id": 1,
    "sender_id": 1,
    "sender_username": "alice",
    "content": "Hi there!",
    "timestamp": "2024-01-01T12:00:00Z"
}

{
    "type": "user_status",
    "user_id": 2,
    "username": "bob",
    "is_online": true,
    "timestamp": "2024-01-01T12:00:00Z"
}

{
    "type": "offline_reminder",
    "user_id": 1,
    "username": "alice",
    "message": "You have been offline for 5 hours",
    "timestamp": "2024-01-01T12:00:00Z"
}
```

## Requirements for WebSocket Testing

1. ✅ Django server running
2. ✅ Use `daphne` (not `runserver`):
   ```bash
   daphne -b 0.0.0.0 -p 8000 core.asgi:application
   ```
3. ✅ WebSocket client (browser, Postman, Python, etc.)
4. ✅ Authenticated user (can use JWT token or Django session)

## Common WebSocket Errors

| Error | Solution |
|-------|----------|
| Connection refused | Server not running |
| Invalid protocol | Use `ws://` not `http://` |
| 403 Forbidden | User not authenticated |
| Connection timeout | Check firewall, check port 8000 |

---

**To test WebSocket, use JavaScript in browser console, Postman WebSocket, or a WebSocket client library.**

The URL `ws://localhost:8000/ws/notifications/` is not a command - it's a connection endpoint!
