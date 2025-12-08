from django.contrib import admin
from .models import VoiceInteraction, ChatMessage, ResumeAnalysis, JobRecommendation


@admin.register(VoiceInteraction)
class VoiceInteractionAdmin(admin.ModelAdmin):
    list_display = ('user', 'intent', 'confidence_score', 'is_helpful', 'created_at')
    list_filter = ('intent', 'is_helpful', 'created_at')
    search_fields = ('user__email', 'transcribed_text')
    readonly_fields = ('created_at',)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'session_id', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email', 'session_id')
    readonly_fields = ('created_at',)


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ('user', 'years_of_experience', 'analyzed_at')
    list_filter = ('analyzed_at',)
    search_fields = ('user__email',)
    readonly_fields = ('analyzed_at',)


@admin.register(JobRecommendation)
class JobRecommendationAdmin(admin.ModelAdmin):
    list_display = ('user', 'job_id', 'similarity_score', 'user_action', 'recommended_at')
    list_filter = ('user_action', 'recommended_at')
    search_fields = ('user__email',)
    readonly_fields = ('recommended_at',)
