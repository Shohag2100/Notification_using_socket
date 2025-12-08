from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from notification.models import Message, Notification, UserSession, UserLocation
from notification.serializers import (
    MessageSerializer, CreateMessageSerializer,
    NotificationSerializer, UserSessionSerializer,
    UserLocationSerializer, UpdateLocationSerializer
)
from account.models import User
from django.utils import timezone
from django.db.models import Q


class MessageViewSet(viewsets.ModelViewSet):
    """Message management endpoints"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        # Get messages sent to or by the current user
        return Message.objects.filter(Q(receiver=user) | Q(sender=user))
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CreateMessageSerializer
        return MessageSerializer
    
    def perform_create(self, serializer):
        """Create message with current user as sender"""
        message = serializer.save(sender=self.request.user)
        
        # Create notification for receiver
        receiver = message.receiver
        Notification.objects.create(
            user=receiver,
            sender=self.request.user,
            notification_type='message',
            title=f'New message from {self.request.user.username}',
            message=message.content[:100],
            data={'message_id': message.id}
        )
    
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread messages for current user"""
        messages = Message.objects.filter(receiver=request.user, is_read=False)
        serializer = self.get_serializer(messages, many=True)
        return Response({
            'count': messages.count(),
            'messages': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark a message as read"""
        message = self.get_object()
        if message.receiver != request.user:
            return Response({'detail': 'You cannot mark other messages as read'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        message.mark_as_read()
        serializer = self.get_serializer(message)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def conversation(self, request):
        """Get conversation with a specific user"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response({'detail': 'user_id parameter required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            other_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        messages = Message.objects.filter(
            Q(sender=request.user, receiver=other_user) |
            Q(sender=other_user, receiver=request.user)
        ).order_by('created_at')
        
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """Notification management endpoints"""
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications"""
        notifications = Notification.objects.filter(user=request.user, is_read=False)
        serializer = self.get_serializer(notifications, many=True)
        return Response({
            'count': notifications.count(),
            'notifications': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read"""
        notification = self.get_object()
        if notification.user != request.user:
            return Response({'detail': 'You cannot mark other notifications as read'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        notification.mark_as_read()
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all unread notifications as read"""
        notifications = Notification.objects.filter(user=request.user, is_read=False)
        count = notifications.update(is_read=True, read_at=timezone.now())
        return Response({
            'message': f'{count} notifications marked as read',
            'count': count
        })


class UserSessionViewSet(viewsets.ModelViewSet):
    """User session tracking"""
    permission_classes = [IsAuthenticated]
    serializer_class = UserSessionSerializer
    
    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def start_session(self, request):
        """Start a new user session"""
        session_id = request.data.get('session_id')
        ip_address = request.META.get('REMOTE_ADDR')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        if not session_id:
            return Response({'detail': 'session_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        session = UserSession.objects.create(
            user=request.user,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Update user status
        request.user.is_online = True
        request.user.last_seen = timezone.now()
        request.user.save()
        
        serializer = self.get_serializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def end_session(self, request):
        """End user session"""
        session_id = request.data.get('session_id')
        if not session_id:
            return Response({'detail': 'session_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            session = UserSession.objects.get(session_id=session_id, user=request.user)
            session.disconnected_at = timezone.now()
            session.is_active = False
            session.save()
            
            # Check if user has any active sessions
            active_sessions = UserSession.objects.filter(user=request.user, is_active=True).exists()
            if not active_sessions:
                request.user.is_online = False
                request.user.last_seen = timezone.now()
                request.user.save()
            
            serializer = self.get_serializer(session)
            return Response(serializer.data)
        except UserSession.DoesNotExist:
            return Response({'detail': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)


class UserLocationViewSet(viewsets.ViewSet):
    """User location tracking endpoints"""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def update_location(self, request):
        """Update user's current location"""
        serializer = UpdateLocationSerializer(data=request.data)
        
        if serializer.is_valid():
            latitude = serializer.validated_data.get('latitude')
            longitude = serializer.validated_data.get('longitude')
            
            # Validate coordinates
            if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
                return Response(
                    {'detail': 'Invalid latitude or longitude'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            location, created = UserLocation.objects.update_or_create(
                user=request.user,
                defaults={
                    'latitude': latitude,
                    'longitude': longitude,
                    'accuracy': serializer.validated_data.get('accuracy'),
                    'altitude': serializer.validated_data.get('altitude'),
                    'address': serializer.validated_data.get('address', ''),
                    'city': serializer.validated_data.get('city', ''),
                    'country': serializer.validated_data.get('country', ''),
                }
            )
            
            result_serializer = UserLocationSerializer(location)
            return Response(result_serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def my_location(self, request):
        """Get current user's location"""
        try:
            location = UserLocation.objects.get(user=request.user)
            serializer = UserLocationSerializer(location)
            return Response(serializer.data)
        except UserLocation.DoesNotExist:
            return Response(
                {'detail': 'Location not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def nearby_users(self, request):
        """Get nearby users within specified radius (in kilometers)"""
        radius_km = request.query_params.get('radius', 5)  # Default 5km
        
        try:
            user_location = UserLocation.objects.get(user=request.user)
            lat = user_location.latitude
            lon = user_location.longitude
            
            # Simple distance calculation (Haversine formula approximation)
            from django.db.models import FloatField
            from django.db.models.functions import ACos, Cos, Radians, Sin
            import math
            
            # Convert radius to degrees (rough approximation: 1 degree ≈ 111 km)
            radius_degrees = float(radius_km) / 111.0
            
            nearby = UserLocation.objects.filter(
                latitude__gte=lat - radius_degrees,
                latitude__lte=lat + radius_degrees,
                longitude__gte=lon - radius_degrees,
                longitude__lte=lon + radius_degrees,
            ).exclude(user=request.user)
            
            serializer = UserLocationSerializer(nearby, many=True)
            return Response({
                'radius_km': radius_km,
                'center': {
                    'latitude': lat,
                    'longitude': lon
                },
                'nearby_users': serializer.data
            })
        except UserLocation.DoesNotExist:
            return Response(
                {'detail': 'Your location not found. Update location first.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def user_location(self, request):
        """Get specific user's location (public endpoint)"""
        user_id = request.query_params.get('user_id')
        
        if not user_id:
            return Response(
                {'detail': 'user_id parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
            location = UserLocation.objects.get(user=user)
            serializer = UserLocationSerializer(location)
            return Response(serializer.data)
        except (User.DoesNotExist, UserLocation.DoesNotExist):
            return Response(
                {'detail': 'User or location not found'},
                status=status.HTTP_404_NOT_FOUND
            )

