from django.db import models
from accounts.models import User
from jobsapp.models import Job
from datetime import timedelta
from django.utils import timezone
from utils.sqlite_json_field import SQLiteJSONField


class VoiceInteraction(models.Model):
    """Log all voice interactions for analytics and improvement"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='voice_interactions')
    audio_file = models.FileField(upload_to='voice_interactions/', null=True, blank=True)
    transcribed_text = models.TextField(help_text="Transcribed text from user's voice input")
    ai_response = models.TextField(help_text="AI-generated response to user's voice input")
    intent = models.CharField(max_length=100, choices=[
        ('search', 'Job Search'),
        ('apply', 'Job Application'),
        ('profile', 'Profile Query'),
        ('nav', 'Navigation'),
        ('info', 'Information'),
        ('other', 'Other'),
    ], default='other')
    confidence_score = models.FloatField(default=0.0, help_text="Intent detection confidence (0.0-1.0)")
    processing_time_ms = models.IntegerField(default=0, help_text="Time taken to process voice (milliseconds)")
    error_message = models.TextField(blank=True, help_text="Any error encountered during processing")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_helpful = models.BooleanField(null=True, blank=True, help_text='User feedback on response helpfulness')
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['intent']),
        ]
        verbose_name = "Voice Interaction"
        verbose_name_plural = "Voice Interactions"

    def __str__(self):
        return f"Voice: {self.user.email} - {self.intent} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class ChatMessage(models.Model):
    """Store chat conversation history"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    user_message = models.TextField(help_text="User's message in the conversation")
    bot_response = models.TextField(help_text="AI Bot's response to user's message")
    session_id = models.CharField(max_length=255, db_index=True, help_text="Unique session identifier for conversation tracking")
    message_type = models.CharField(max_length=20, choices=[
        ('text', 'Text Message'),
        ('voice', 'Voice Transcribed'),
        ('search', 'Search Query'),
    ], default='text')
    is_resolved = models.BooleanField(default=False, help_text="Whether user's query was resolved")
    response_time_ms = models.IntegerField(default=0, help_text="Time taken to generate response (milliseconds)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'session_id']),
            models.Index(fields=['-created_at']),
        ]
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"

    def __str__(self):
        return f"Chat: {self.user.email} - Session {self.session_id[:8]}... - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class ResumeAnalysis(models.Model):
    """Store AI analysis of resumes"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='resume_analysis')
    extracted_skills = SQLiteJSONField(default=list, help_text="List of extracted technical and soft skills")
    years_of_experience = models.IntegerField(default=0, help_text="Total years of professional experience")
    education = SQLiteJSONField(default=list, help_text="List of education entries (degree, field, institution)")
    job_titles = SQLiteJSONField(default=list, help_text="List of previous job titles extracted from resume")
    key_phrases = SQLiteJSONField(default=list, help_text="Important key phrases and achievements")
    summary = models.TextField(blank=True, help_text="Auto-generated professional summary of resume")
    parsed_file_name = models.CharField(max_length=255, blank=True, help_text="Name of parsed resume file")
    parsing_confidence = models.FloatField(default=0.0, help_text="Confidence score of parsing accuracy")
    email_extracted = models.CharField(max_length=255, blank=True, help_text="Email extracted from resume")
    phone_extracted = models.CharField(max_length=20, blank=True, help_text="Phone number extracted from resume")
    analyzed_at = models.DateTimeField(auto_now=True, help_text="Last time resume was analyzed")
    
    class Meta:
        ordering = ['-analyzed_at']
        verbose_name = "Resume Analysis"
        verbose_name_plural = "Resume Analyses"
    
    def __str__(self):
        return f"Resume Analysis - {self.user.email}"


class JobRecommendation(models.Model):
    """AI-generated job recommendations based on user profile and skills"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_recommendations')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='recommendations', help_text="Recommended job")
    similarity_score = models.FloatField(
        help_text="Semantic similarity score between user profile and job (0.0-1.0)"
    )
    skill_match_percentage = models.FloatField(
        default=0.0,
        help_text="Percentage of job required skills matched in user's profile"
    )
    matched_skills = SQLiteJSONField(default=list, help_text="List of matched skills")
    missing_skills = SQLiteJSONField(default=list, help_text="List of skills user is missing for this job")
    reason = models.TextField(help_text="AI-generated reason for recommendation")
    recommended_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(help_text="When this recommendation becomes stale")
    user_action = models.CharField(max_length=20, choices=[
        ('none', 'Not Viewed'),
        ('viewed', 'Viewed'),
        ('applied', 'Applied'),
        ('saved', 'Saved'),
        ('rejected', 'Rejected'),
    ], default='none', help_text="User's action on this recommendation")
    rating = models.IntegerField(null=True, blank=True, choices=[(i, str(i)) for i in range(1, 6)], help_text="User's rating of this recommendation (1-5 stars)")
    
    class Meta:
        ordering = ['-similarity_score', '-recommended_at']
        indexes = [
            models.Index(fields=['user', '-recommended_at']),
            models.Index(fields=['user', 'user_action']),
        ]
        unique_together = ['user', 'job']  # Only one recommendation per user-job pair
        verbose_name = "Job Recommendation"
        verbose_name_plural = "Job Recommendations"

    def __str__(self):
        return f"Recommendation: {self.user.email} → {self.job.title} ({self.similarity_score:.2f})"

    def is_expired(self):
        """Check if recommendation has expired"""
        return timezone.now() > self.expires_at
