"""
WebSocket Routing Configuration
Routes WebSocket connections to appropriate consumers
"""

from django.urls import path
from .consumers import VoiceStreamConsumer, NotificationConsumer, ChatConsumer

websocket_urlpatterns = [
    # Voice assistant streaming
    path('ws/ai/voice/', VoiceStreamConsumer.as_asgi(), name='ws-voice-assistant'),
    
    # Real-time notifications
    path('ws/notifications/', NotificationConsumer.as_asgi(), name='ws-notifications'),
    
    # Real-time chat
    path('ws/chat/<str:chat_id>/', ChatConsumer.as_asgi(), name='ws-chat'),
]
