from django.db import models
from account.models import User
from django.utils import timezone

class Message(models.Model):
    """Chat message model"""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Message from {self.sender.username} to {self.receiver.username}"
    
    def mark_as_read(self):
        """Mark message as read"""
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


class Notification(models.Model):
    """Notification model for various events"""
    NOTIFICATION_TYPES = [
        ('message', 'New Message'),
        ('offline_reminder', 'Offline Reminder'),
        ('online', 'User Online'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    data = models.JSONField(default=dict, blank=True)  # Extra data like message_id, etc.
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification_type} - {self.user.username}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


class UserSession(models.Model):
    """Track user online/offline sessions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_id = models.CharField(max_length=200, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    connected_at = models.DateTimeField(auto_now_add=True)
    disconnected_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-connected_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_id}"


class UserLocation(models.Model):
    """Track user's current location while using the app"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='current_location')
    latitude = models.FloatField()  # GPS latitude (-90 to 90)
    longitude = models.FloatField()  # GPS longitude (-180 to 180)
    accuracy = models.FloatField(null=True, blank=True)  # Accuracy in meters
    altitude = models.FloatField(null=True, blank=True)  # Altitude in meters
    address = models.CharField(max_length=255, blank=True)  # Reverse geocoded address
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    updated_at = models.DateTimeField(auto_now=True)  # Last location update time
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'User Location'
        verbose_name_plural = 'User Locations'
    
    def __str__(self):
        return f"{self.user.username} - ({self.latitude}, {self.longitude})"
