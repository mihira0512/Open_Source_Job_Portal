from django.db import models
from accounts.models import User
from jobsapp.models import Job
from utils.sqlite_json_field import SQLiteJSONField


class PageView(models.Model):
    """Track page views"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    page_url = models.CharField(max_length=500)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, null=True, blank=True, related_name='views')
    session_id = models.CharField(max_length=255)
    user_agent = models.TextField()
    ip_address = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['job', '-created_at']),
        ]


class SearchQuery(models.Model):
    """Track user search queries"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='searches')
    query = models.CharField(max_length=500)
    filters = SQLiteJSONField(default=dict)  # Search filters used
    results_count = models.IntegerField(default=0)
    session_id = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]


class UserEvent(models.Model):
    """Track user events and interactions"""
    USER_EVENTS = [
        ('login', 'User Login'),
        ('logout', 'User Logout'),
        ('profile_update', 'Profile Update'),
        ('resume_upload', 'Resume Upload'),
        ('job_save', 'Job Saved'),
        ('job_unsave', 'Job Unsaved'),
        ('application', 'Job Application'),
        ('message_sent', 'Message Sent'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=50, choices=USER_EVENTS)
    event_data = SQLiteJSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['event_type']),
        ]


class ConversionFunnel(models.Model):
    """Track conversion funnel steps"""
    FUNNEL_STEPS = [
        ('signup', 'Sign Up'),
        ('profile_complete', 'Profile Complete'),
        ('resume_upload', 'Resume Upload'),
        ('first_search', 'First Search'),
        ('first_application', 'First Application'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='conversion_funnel')
    current_step = models.CharField(max_length=50, choices=FUNNEL_STEPS)
    signup_date = models.DateTimeField(auto_now_add=True)
    profile_complete_date = models.DateTimeField(null=True, blank=True)
    resume_upload_date = models.DateTimeField(null=True, blank=True)
    first_search_date = models.DateTimeField(null=True, blank=True)
    first_application_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = 'Conversion Funnels'
