"""
AI Module URL Configuration
Routes for all AI endpoints
"""

from django.urls import path
from .views import (
    VoiceAssistantAPI,
    ChatAssistantAPI,
    JobRecommendationAPI,
    SimilarJobsAPI,
    SkillMatchAPI,
    VoiceInteractionHistoryAPI,
    ChatHistoryAPI,
    FeedbackAPI,
)

app_name = 'ai'

urlpatterns = [
    # Voice & Chat APIs
    path('voice/', VoiceAssistantAPI.as_view(), name='voice-assistant'),
    path('chat/', ChatAssistantAPI.as_view(), name='chat-assistant'),
    
    # Recommendation APIs
    path('recommendations/', JobRecommendationAPI.as_view(), name='recommendations'),
    path('similar-jobs/<int:job_id>/', SimilarJobsAPI.as_view(), name='similar-jobs'),
    path('skill-match/<int:job_id>/', SkillMatchAPI.as_view(), name='skill-match'),
    
    # History & Feedback
    path('voice-history/', VoiceInteractionHistoryAPI.as_view(), name='voice-history'),
    path('chat-history/', ChatHistoryAPI.as_view(), name='chat-history'),
    path('feedback/', FeedbackAPI.as_view(), name='feedback'),
]
