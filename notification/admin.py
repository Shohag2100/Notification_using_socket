from django.contrib import admin
from notification.models import Message, Notification, UserSession, UserLocation

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender', 'receiver', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'receiver__username']
    readonly_fields = ['created_at', 'read_at']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title']
    readonly_fields = ['created_at', 'read_at']

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'session_id', 'is_active', 'connected_at']
    list_filter = ['is_active', 'connected_at']
    search_fields = ['user__username', 'session_id']
    readonly_fields = ['connected_at', 'disconnected_at']

@admin.register(UserLocation)
class UserLocationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'latitude', 'longitude', 'city', 'updated_at']
    list_filter = ['updated_at', 'city', 'country']
    search_fields = ['user__username', 'address', 'city', 'country']
    readonly_fields = ['created_at', 'updated_at']

