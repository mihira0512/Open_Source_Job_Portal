"""
Dashboard Views - Analytics and statistics
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q, Avg
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from datetime import timedelta

from jobsapp.models import Job, Applicant
from accounts.models import User


@method_decorator(cache_page(60 * 5), name='dispatch')  # 5-minute cache
class JobSeekerDashboardAPI(APIView):
    """
    Job seeker dashboard with application stats and insights
    
    GET /api/dashboard/jobseeker/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get dashboard data for job seeker with enhanced analytics"""
        user = request.user
        
        # Application stats
        total_applications = Applicant.objects.filter(user=user).count()
        pending_applications = Applicant.objects.filter(user=user, status='pending').count()
        accepted_applications = Applicant.objects.filter(user=user, status='accepted').count()
        rejected_applications = Applicant.objects.filter(user=user, status='rejected').count()
        shortlisted_applications = Applicant.objects.filter(user=user, status='shortlisted').count()
        interviewed_applications = Applicant.objects.filter(user=user, status='interviewed').count()
        
        # Weekly comparison
        last_week = timezone.now() - timedelta(days=7)
        last_two_weeks = timezone.now() - timedelta(days=14)
        
        this_week_apps = Applicant.objects.filter(user=user, created_at__gte=last_week).count()
        previous_week_apps = Applicant.objects.filter(
            user=user, 
            created_at__gte=last_two_weeks,
            created_at__lt=last_week
        ).count()
        
        # Calculate conversion rate (acceptance rate)
        response_rate = 0
        if total_applications > 0:
            responses = accepted_applications + rejected_applications
            response_rate = round((responses / total_applications) * 100, 2)
        
        acceptance_rate = 0
        if (accepted_applications + rejected_applications) > 0:
            acceptance_rate = round(
                (accepted_applications / (accepted_applications + rejected_applications)) * 100, 
                2
            )
        
        # Recent applications
        recent_applications = Applicant.objects.filter(
            user=user
        ).select_related('job').order_by('-created_at')[:5]
        
        # Applications by status over time (last 30 days)
        last_30_days = timezone.now() - timedelta(days=30)
        applications_by_date = Applicant.objects.filter(
            user=user,
            created_at__gte=last_30_days
        ).extra(
            select={'date': 'DATE(created_at)'}
        ).values('date').annotate(count=Count('id')).order_by('date')
        
        return Response({
            'success': True,
            'stats': {
                'total_applications': total_applications,
                'pending': pending_applications,
                'accepted': accepted_applications,
                'rejected': rejected_applications,
                'shortlisted': shortlisted_applications,
                'interviewed': interviewed_applications,
            },
            'metrics': {
                'response_rate': response_rate,
                'acceptance_rate': acceptance_rate,
                'weekly_applications': this_week_apps,
                'previous_week_applications': previous_week_apps,
                'week_over_week_change': this_week_apps - previous_week_apps,
            },
            'recent_applications': [
                {
                    'job_id': app.job.id,
                    'job_title': app.job.title,
                    'company': app.job.company_name,
                    'status': app.get_status,
                    'applied_date': app.created_at.isoformat(),
                    'location': app.job.location,
                    'salary': app.job.salary,
                }
                for app in recent_applications
            ],
            'applications_timeline': list(applications_by_date),
        })


@method_decorator(cache_page(60 * 5), name='dispatch')  # 5-minute cache
class EmployerDashboardAPI(APIView):
    """
    Employer dashboard with job posting and applicant stats
    
    GET /api/dashboard/employer/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get dashboard data for employer with enhanced analytics"""
        user = request.user
        
        # Job posting stats
        total_jobs = Job.objects.filter(user=user).count()
        active_jobs = Job.objects.filter(user=user, filled=False).count()
        filled_jobs = Job.objects.filter(user=user, filled=True).count()
        
        # Applicant stats (updated for TextChoices)
        total_applicants = Applicant.objects.filter(job__user=user).count()
        pending_applicants = Applicant.objects.filter(job__user=user, status='pending').count()
        accepted_applicants = Applicant.objects.filter(job__user=user, status='accepted').count()
        rejected_applicants = Applicant.objects.filter(job__user=user, status='rejected').count()
        shortlisted_applicants = Applicant.objects.filter(job__user=user, status='shortlisted').count()
        
        # Weekly comparison
        last_week = timezone.now() - timedelta(days=7)
        this_week_applicants = Applicant.objects.filter(
            job__user=user, 
            created_at__gte=last_week
        ).count()
        
        # Average applicants per job
        avg_applicants_per_job = 0
        if total_jobs > 0:
            avg_applicants_per_job = round(total_applicants / total_jobs, 2)
        
        # Time to hire (average days from job posting to acceptance)
        from django.db.models import F, ExpressionWrapper, fields as model_fields
        
        time_to_hire_avg = Applicant.objects.filter(
            job__user=user,
            status='accepted'
        ).annotate(
            days_to_hire=ExpressionWrapper(
                F('status_updated_at') - F('job__created_at'),
                output_field=model_fields.DurationField()
            )
        ).aggregate(avg_days=Avg('days_to_hire'))
        
        avg_time_to_hire_days = 0
        if time_to_hire_avg['avg_days']:
            avg_time_to_hire_days = round(time_to_hire_avg['avg_days'].days, 1)
        
        # Recent jobs
        recent_jobs = Job.objects.filter(user=user).order_by('-created_at')[:5]
        
        # Top jobs by applicants
        top_jobs = Job.objects.filter(
            user=user
        ).annotate(
            applicant_count=Count('applicants')
        ).order_by('-applicant_count')[:5]
        
        return Response({
            'success': True,
            'stats': {
                'total_jobs': total_jobs,
                'active_jobs': active_jobs,
                'filled_jobs': filled_jobs,
                'total_applicants': total_applicants,
                'pending_applicants': pending_applicants,
                'accepted_applicants': accepted_applicants,
                'rejected_applicants': rejected_applicants,
                'shortlisted_applicants': shortlisted_applicants,
            },
            'metrics': {
                'avg_applicants_per_job': avg_applicants_per_job,
                'weekly_applicants': this_week_applicants,
                'avg_time_to_hire_days': avg_time_to_hire_days,
                'fill_rate': round((filled_jobs / total_jobs * 100), 2) if total_jobs > 0 else 0,
            },
            'recent_jobs': [
                {
                    'job_id': job.id,
                    'title': job.title,
                    'created_date': job.created_at.isoformat(),
                    'applicants': job.applicants.count(),
                    'status': 'Filled' if job.filled else 'Active',
                }
                for job in recent_jobs
            ],
            'top_jobs': [
                {
                    'job_id': job.id,
                    'title': job.title,
                    'applicant_count': job.applicant_count,
                }
                for job in top_jobs
            ],
        })


class AdminDashboardAPI(APIView):
    """
    Admin dashboard with platform-wide statistics
    
    GET /api/dashboard/admin/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get admin dashboard data"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Admin access required'},
                status=403
            )
        
        # Platform stats
        total_users = User.objects.count()
        total_jobs = Job.objects.count()
        total_applications = Applicant.objects.count()
        active_jobs = Job.objects.filter(filled=False).count()
        
        # Last 30 days stats
        last_30_days = timezone.now() - timedelta(days=30)
        new_users = User.objects.filter(date_joined__gte=last_30_days).count()
        new_jobs = Job.objects.filter(created_at__gte=last_30_days).count()
        new_applications = Applicant.objects.filter(created_at__gte=last_30_days).count()
        
        return Response({
            'success': True,
            'platform_stats': {
                'total_users': total_users,
                'total_jobs': total_jobs,
                'total_applications': total_applications,
                'active_jobs': active_jobs,
            },
            'last_30_days': {
                'new_users': new_users,
                'new_jobs': new_jobs,
                'new_applications': new_applications,
            },
        })
