import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from notification.models import Message, Notification, UserSession, UserLocation
from account.models import User
from django.utils import timezone
from datetime import timedelta

class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time notifications"""
    
    async def connect(self):
        """Handle WebSocket connection"""
        self.user = self.scope["user"]
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.user_id = self.user.id
        self.room_name = f"notification_{self.user_id}"
        self.room_group_name = f"notification_{self.user_id}"
        
        # Join notification room
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Update user online status
        await self.set_user_online()
        
        # Notify other users
        await self.channel_layer.group_send(
            "notification_all",
            {
                "type": "user_status_changed",
                "user_id": self.user_id,
                "username": self.user.username,
                "is_online": True,
            }
        )
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave notification room
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        
        # Update user offline status
        await self.set_user_offline()
        
        # Notify other users
        await self.channel_layer.group_send(
            "notification_all",
            {
                "type": "user_status_changed",
                "user_id": self.user_id,
                "username": self.user.username,
                "is_online": False,
            }
        )
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': timezone.now().isoformat()
                }))
            
            elif message_type == 'send_message':
                await self.handle_send_message(data)
            
            elif message_type == 'get_unread':
                await self.handle_get_unread()
            
            elif message_type == 'update_location':
                await self.handle_update_location(data)
        
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
    
    async def handle_send_message(self, data):
        """Handle sending a message"""
        receiver_id = data.get('receiver_id')
        content = data.get('content')
        
        if not receiver_id or not content:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'receiver_id and content are required'
            }))
            return
        
        try:
            receiver = await database_sync_to_async(User.objects.get)(id=receiver_id)
            message = await database_sync_to_async(Message.objects.create)(
                sender=self.user,
                receiver=receiver,
                content=content
            )
            
            # Create notification
            await database_sync_to_async(Notification.objects.create)(
                user=receiver,
                sender=self.user,
                notification_type='message',
                title=f'New message from {self.user.username}',
                message=content[:100],
                data={'message_id': message.id}
            )
            
            # Send notification to receiver
            await self.channel_layer.group_send(
                f"notification_{receiver_id}",
                {
                    "type": "new_message",
                    "message_id": message.id,
                    "sender_id": self.user_id,
                    "sender_username": self.user.username,
                    "content": content,
                    "timestamp": message.created_at.isoformat(),
                }
            )
            
            await self.send(text_data=json.dumps({
                'type': 'message_sent',
                'message_id': message.id,
                'status': 'success'
            }))
        
        except User.DoesNotExist:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Receiver not found'
            }))
    
    async def handle_get_unread(self):
        """Handle getting unread messages"""
        unread_count = await database_sync_to_async(self.get_unread_count)()
        
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': unread_count
        }))
    
    async def handle_update_location(self, data):
        """Handle location update"""
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        accuracy = data.get('accuracy')
        altitude = data.get('altitude')
        address = data.get('address', '')
        city = data.get('city', '')
        country = data.get('country', '')
        
        if latitude is None or longitude is None:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'latitude and longitude are required'
            }))
            return
        
        # Validate coordinates
        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid latitude or longitude'
            }))
            return
        
        try:
            location = await database_sync_to_async(self.update_user_location)(
                latitude, longitude, accuracy, altitude, address, city, country
            )
            
            # Broadcast location update to all users
            await self.channel_layer.group_send(
                "notification_all",
                {
                    "type": "user_location_updated",
                    "user_id": self.user_id,
                    "username": self.user.username,
                    "latitude": latitude,
                    "longitude": longitude,
                    "city": city,
                    "country": country,
                    "timestamp": timezone.now().isoformat(),
                }
            )
            
            await self.send(text_data=json.dumps({
                'type': 'location_updated',
                'latitude': latitude,
                'longitude': longitude,
                'city': city,
                'country': country,
                'status': 'success'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    def update_user_location(self, latitude, longitude, accuracy, altitude, address, city, country):
        """Update user location in database"""
        location, created = UserLocation.objects.update_or_create(
            user=self.user,
            defaults={
                'latitude': latitude,
                'longitude': longitude,
                'accuracy': accuracy,
                'altitude': altitude,
                'address': address,
                'city': city,
                'country': country,
            }
        )
        return location
    
    def get_unread_count(self):
        """Get unread messages count"""
        return Message.objects.filter(receiver=self.user, is_read=False).count()
    
    # WebSocket message handlers
    async def new_message(self, event):
        """Send new message notification"""
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'message_id': event['message_id'],
            'sender_id': event['sender_id'],
            'sender_username': event['sender_username'],
            'content': event['content'],
            'timestamp': event['timestamp'],
        }))
    
    async def new_notification(self, event):
        """Send notification"""
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification_id': event['notification_id'],
            'notification_type': event['notification_type'],
            'title': event['title'],
            'message': event['message'],
            'timestamp': event['timestamp'],
        }))
    
    async def user_status_changed(self, event):
        """Handle user status change"""
        await self.send(text_data=json.dumps({
            'type': 'user_status',
            'user_id': event['user_id'],
            'username': event['username'],
            'is_online': event['is_online'],
            'timestamp': timezone.now().isoformat(),
        }))
    
    async def offline_reminder(self, event):
        """Send offline reminder notification"""
        await self.send(text_data=json.dumps({
            'type': 'offline_reminder',
            'user_id': event['user_id'],
            'username': event['username'],
            'message': f'You have been offline for {event["hours"]} hours',
            'timestamp': event['timestamp'],
        }))
    
    async def user_location_updated(self, event):
        """Broadcast user location update"""
        await self.send(text_data=json.dumps({
            'type': 'user_location_updated',
            'user_id': event['user_id'],
            'username': event['username'],
            'latitude': event['latitude'],
            'longitude': event['longitude'],
            'city': event['city'],
            'country': event['country'],
            'timestamp': event['timestamp'],
        }))
    
    # Helper methods
    @database_sync_to_async
    def set_user_online(self):
        """Set user as online"""
        user = User.objects.get(id=self.user_id)
        user.is_online = True
        user.last_seen = timezone.now()
        user.save()
    
    @database_sync_to_async
    def set_user_offline(self):
        """Set user as offline"""
        user = User.objects.get(id=self.user_id)
        user.is_online = False
        user.last_seen = timezone.now()
        user.save()
