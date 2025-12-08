from rest_framework import serializers
from notification.models import Message, Notification, UserSession, UserLocation
from account.serializers import UserSerializer

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'receiver', 'content', 'is_read', 'created_at', 'read_at']
        read_only_fields = ['id', 'sender', 'is_read', 'created_at', 'read_at']


class CreateMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['receiver', 'content']


class NotificationSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = ['id', 'user', 'sender', 'notification_type', 'title', 'message', 'is_read', 'data', 'created_at', 'read_at']
        read_only_fields = ['id', 'user', 'is_read', 'created_at', 'read_at']


class UserSessionSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserSession
        fields = ['id', 'user', 'session_id', 'ip_address', 'user_agent', 'connected_at', 'disconnected_at', 'is_active']
        read_only_fields = ['id', 'user', 'connected_at', 'disconnected_at']


class UserLocationSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserLocation
        fields = ['id', 'user', 'latitude', 'longitude', 'accuracy', 'altitude', 'address', 'city', 'country', 'updated_at', 'created_at']
        read_only_fields = ['id', 'user', 'updated_at', 'created_at']


class UpdateLocationSerializer(serializers.ModelSerializer):
    """Serializer for updating user location"""
    class Meta:
        model = UserLocation
        fields = ['latitude', 'longitude', 'accuracy', 'altitude', 'address', 'city', 'country']
