from django.db import models
from django.utils import timezone
from datetime import timedelta


class JobManager(models.Manager):
    """Enhanced Job Manager with comprehensive query methods"""
    
    def filled(self, *args, **kwargs):
        """Get filled job positions"""
        return self.filter(filled=True, *args, **kwargs)

    def unfilled(self, *args, **kwargs):
        """Get unfilled job positions"""
        return self.filter(filled=False, *args, **kwargs)
    
    def active_jobs(self, *args, **kwargs):
        """Get active jobs (unfilled and not expired)"""
        return self.filter(
            filled=False,
            last_date__gte=timezone.now(),
            *args,
            **kwargs
        )
    
    def expired_jobs(self, *args, **kwargs):
        """Get expired jobs (past last_date)"""
        return self.filter(
            last_date__lt=timezone.now(),
            *args,
            **kwargs
        )
    
    def by_location(self, location, *args, **kwargs):
        """
        Filter jobs by location (case-insensitive, partial match)
        
        Args:
            location (str): Location to search for
        """
        return self.filter(location__icontains=location, *args, **kwargs)
    
    def by_category(self, category, *args, **kwargs):
        """
        Filter jobs by category (case-insensitive, exact match)
        
        Args:
            category (str): Category to filter by
        """
        return self.filter(category__iexact=category, *args, **kwargs)
    
    def by_type(self, job_type, *args, **kwargs):
        """
        Filter jobs by type (Full time, Part time, Internship)
        
        Args:
            job_type (str): Job type ("1", "2", or "3")
        """
        return self.filter(type=job_type, *args, **kwargs)
    
    def by_salary_range(self, min_salary=None, max_salary=None, *args, **kwargs):
        """
        Filter jobs by salary range
        
        Args:
            min_salary (int): Minimum salary
            max_salary (int): Maximum salary
        """
        queryset = self.filter(*args, **kwargs)
        
        if min_salary is not None:
            queryset = queryset.filter(salary__gte=min_salary)
        
        if max_salary is not None:
            queryset = queryset.filter(salary__lte=max_salary)
        
        return queryset
    
    def remote_jobs(self, *args, **kwargs):
        """Get jobs that offer remote work"""
        return self.filter(remote_work=True, *args, **kwargs)
    
    def recent_jobs(self, days=7, *args, **kwargs):
        """
        Get jobs posted in the last N days
        
        Args:
            days (int): Number of days to look back (default: 7)
        """
        cutoff_date = timezone.now() - timedelta(days=days)
        return self.filter(created_at__gte=cutoff_date, *args, **kwargs)
    
    def by_company(self, company_name, *args, **kwargs):
        """
        Filter jobs by company name (case-insensitive, partial match)
        
        Args:
            company_name (str): Company name to search for
        """
        return self.filter(company_name__icontains=company_name, *args, **kwargs)
    
    def with_related(self):
        """Optimize queries by pre-fetching related data"""
        return self.select_related('user').prefetch_related('tags', 'applicants')
    
    def for_user(self, user, *args, **kwargs):
        """Get all jobs posted by a specific user"""
        return self.filter(user=user, *args, **kwargs)
    
    def accepting_applications(self, *args, **kwargs):
        """Get jobs that are still accepting applications (unfilled and not expired)"""
        return self.active_jobs(*args, **kwargs)
