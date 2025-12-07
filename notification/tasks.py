from celery import shared_task
from notification.models import Notification
from account.models import User
from django.utils import timezone
from datetime import timedelta
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

@shared_task
def check_offline_users():
    """
    Check users who have been offline for more than 5 hours
    and send them a notification
    """
    five_hours_ago = timezone.now() - timedelta(hours=5)
    offline_users = User.objects.filter(
        is_online=False,
        last_seen__lt=five_hours_ago
    )
    
    channel_layer = get_channel_layer()
    
    for user in offline_users:
        # Check if notification already exists for this hour
        existing_notification = Notification.objects.filter(
            user=user,
            notification_type='offline_reminder',
            created_at__gte=timezone.now() - timedelta(hours=1)
        ).exists()
        
        if not existing_notification:
            # Create notification
            notification = Notification.objects.create(
                user=user,
                notification_type='offline_reminder',
                title='Long time no see',
                message='You have been offline for 5 hours. We miss you!',
                data={'hours': 5}
            )
            
            # Send WebSocket notification if user has active connection
            async_to_sync(channel_layer.group_send)(
                f"notification_{user.id}",
                {
                    "type": "offline_reminder",
                    "user_id": user.id,
                    "username": user.username,
                    "hours": 5,
                    "timestamp": timezone.now().isoformat(),
                }
            )
    
    return f"Checked {offline_users.count()} offline users"
