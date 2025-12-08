"""
Background Tasks using Huey
Handles async operations like resume parsing, email notifications, and job recommendations
"""

import logging
from huey import crontab
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from jobsapp.models import Job, Applicant
from accounts.models import User
from ai.models import ResumeAnalysis
from jobsapp.utils.resume_parser import get_resume_parser
from ai.ai_job_matcher import get_recommendation_engine

logger = logging.getLogger(__name__)

# Get the Huey instance from settings
from huey import RedisHuey

huey = RedisHuey(
    settings.HUEY['name'],
    redis_config=settings.HUEY['redis']
)


@huey.task()
def parse_resume_async(user_id, file_path):
    """
    Asynchronously parse uploaded resume
    Extracts skills, experience, education, and creates AI analysis
    
    Args:
        user_id: User ID who uploaded the resume
        file_path: Path to resume file
    """
    try:
        user = User.objects.get(id=user_id)
        parser = get_resume_parser()
        
        if not parser:
            logger.error("Resume parser unavailable")
            return
        
        # Parse resume
        resume_data = parser.parse_resume(file_path)
        
        # Save or update resume analysis
        ResumeAnalysis.objects.update_or_create(
            user=user,
            defaults={
                'extracted_skills': resume_data.get('skills', []),
                'years_of_experience': resume_data.get('experience_years', 0),
                'education': resume_data.get('education', []),
                'key_phrases': resume_data.get('key_phrases', []),
                'summary': resume_data.get('summary', ''),
            }
        )
        
        logger.info(f"Resume parsed successfully for user {user.id}")
        
        # Trigger job recommendations
        generate_job_recommendations.schedule(args=(user_id,), delay=5)
        
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
    except Exception as e:
        logger.error(f"Resume parsing error for user {user_id}: {str(e)}")


@huey.task()
def generate_job_recommendations(user_id):
    """
    Generate personalized job recommendations for a user
    Uses semantic similarity between user profile and job descriptions
    
    Args:
        user_id: User ID to generate recommendations for
    """
    try:
        user = User.objects.get(id=user_id)
        engine = get_recommendation_engine()
        
        if not engine:
            logger.warning("Recommendation engine unavailable")
            return
        
        # Generate recommendations
        recommendations = engine.recommend_jobs(user, limit=20)
        logger.info(f"Generated {len(recommendations)} recommendations for user {user.id}")
        
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
    except Exception as e:
        logger.error(f"Recommendation generation error: {str(e)}")


@huey.task()
def send_application_confirmation_email(applicant_id):
    """
    Send confirmation email after job application
    
    Args:
        applicant_id: Applicant ID
    """
    try:
        applicant = Applicant.objects.select_related('user', 'job').get(id=applicant_id)
        
        subject = f"Application Received - {applicant.job.title} at {applicant.job.company_name}"
        
        context = {
            'user_name': applicant.user.get_full_name() or applicant.user.email,
            'job_title': applicant.job.title,
            'company_name': applicant.job.company_name,
            'application_date': applicant.created_at.strftime('%B %d, %Y'),
        }
        
        html_message = render_to_string('emails/application_confirmation.html', context)
        
        send_mail(
            subject,
            f"Your application for {applicant.job.title} has been received.",
            settings.DEFAULT_FROM_EMAIL,
            [applicant.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"Confirmation email sent for applicant {applicant_id}")
        
    except Applicant.DoesNotExist:
        logger.error(f"Applicant {applicant_id} not found")
    except Exception as e:
        logger.error(f"Email send error: {str(e)}")


@huey.task()
def send_job_alerts(user_id):
    """
    Send personalized job alert emails to users with saved searches
    
    Args:
        user_id: User ID to send alerts to
    """
    try:
        user = User.objects.get(id=user_id)
        
        # Get recommended jobs
        engine = get_recommendation_engine()
        if not engine:
            return
        
        recommendations = engine.recommend_jobs(user, limit=10)
        
        if not recommendations:
            return
        
        subject = "New Job Recommendations - Your Daily Job Alert"
        
        context = {
            'user_name': user.get_full_name() or user.email,
            'recommendations': recommendations,
        }
        
        html_message = render_to_string('emails/job_alert.html', context)
        
        send_mail(
            subject,
            "Check out new job recommendations based on your profile!",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"Job alert sent to user {user_id}")
        
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
    except Exception as e:
        logger.error(f"Job alert error: {str(e)}")


@huey.task()
def cleanup_old_interactions():
    """
    Clean up old voice and chat interactions (older than 30 days)
    Runs automatically via periodic task
    """
    from datetime import timedelta
    from django.utils import timezone
    from ai.models import VoiceInteraction, ChatMessage
    
    try:
        cutoff_date = timezone.now() - timedelta(days=30)
        
        old_voice = VoiceInteraction.objects.filter(created_at__lt=cutoff_date).delete()
        old_chat = ChatMessage.objects.filter(created_at__lt=cutoff_date).delete()
        
        logger.info(f"Cleaned up {old_voice[0]} voice interactions and {old_chat[0]} chat messages")
        
    except Exception as e:
        logger.error(f"Cleanup error: {str(e)}")


@huey.periodic_task(crontab(hour='9', minute='0'))  # Run daily at 9 AM
def daily_job_alerts():
    """Send daily job alerts to all active users"""
    try:
        users = User.objects.filter(is_active=True)
        for user in users:
            send_job_alerts.schedule(args=(user.id,))
        
        logger.info(f"Scheduled job alerts for {users.count()} users")
    except Exception as e:
        logger.error(f"Daily alerts error: {str(e)}")


@huey.periodic_task(crontab(hour='2', minute='0'))  # Run daily at 2 AM
def weekly_cleanup():
    """Run cleanup tasks"""
    cleanup_old_interactions()


@huey.task()
def send_application_status_update(applicant_id, new_status):
    """
    Notify applicant of status change
    
    Args:
        applicant_id: Applicant ID
        new_status: New application status
    """
    try:
        applicant = Applicant.objects.select_related('user', 'job').get(id=applicant_id)
        
        status_text = {
            1: "Pending Review",
            2: "Accepted",
            3: "Rejected",
        }.get(new_status, "Updated")
        
        subject = f"Application Status Update - {applicant.job.title}"
        
        context = {
            'user_name': applicant.user.get_full_name() or applicant.user.email,
            'job_title': applicant.job.title,
            'company_name': applicant.job.company_name,
            'new_status': status_text,
        }
        
        html_message = render_to_string('emails/status_update.html', context)
        
        send_mail(
            subject,
            f"Your application status has been updated to: {status_text}",
            settings.DEFAULT_FROM_EMAIL,
            [applicant.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"Status update email sent for applicant {applicant_id}")
        
    except Exception as e:
        logger.error(f"Status update email error: {str(e)}")


# Export Huey for use in settings
__all__ = [
    'huey',
    'parse_resume_async',
    'generate_job_recommendations',
    'send_application_confirmation_email',
    'send_job_alerts',
    'cleanup_old_interactions',
    'daily_job_alerts',
    'weekly_cleanup',
    'send_application_status_update',
]
