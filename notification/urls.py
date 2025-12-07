from django.urls import path, include
from rest_framework.routers import DefaultRouter
from notification.views import MessageViewSet, NotificationViewSet, UserSessionViewSet

router = DefaultRouter()
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'sessions', UserSessionViewSet, basename='session')

urlpatterns = [
    path('', include(router.urls)),
]
