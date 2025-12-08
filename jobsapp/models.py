from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator

from accounts.models import User
from tags.models import Tag
from utils.sqlite_json_field import SQLiteJSONField

from .manager import JobManager

JOB_TYPE = (("1", "Full time"), ("2", "Part time"), ("3", "Internship"))


class Job(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=300, db_index=True)
    description = models.TextField()
    location = models.CharField(max_length=150, db_index=True)
    type = models.CharField(choices=JOB_TYPE, max_length=10, db_index=True)
    category = models.CharField(max_length=100, db_index=True)
    last_date = models.DateTimeField()
    company_name = models.CharField(max_length=100)
    company_description = models.CharField(max_length=300)
    website = models.CharField(max_length=100, default="")
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    filled = models.BooleanField(default=False, db_index=True)
    salary = models.IntegerField(default=0, blank=True, validators=[MinValueValidator(0)])
    salary_currency = models.CharField(max_length=3, default="USD", help_text="Currency code (USD, EUR, INR, etc.)")
    salary_max = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)], help_text="Maximum salary for range")
    remote_work = models.BooleanField(default=False, help_text="Remote work available")
    experience_required = models.CharField(max_length=50, blank=True, help_text="e.g., '2-5 years', 'Entry level'")
    skills_required = SQLiteJSONField(default=list, blank=True, help_text="List of required skills")
    benefits = models.TextField(blank=True, help_text="Job benefits and perks")
    tags = models.ManyToManyField(Tag)
    vacancy = models.IntegerField(default=1, validators=[MinValueValidator(1)])

    objects = JobManager()

    class Meta:
        ordering = ["id"]

    def get_absolute_url(self):
        return reverse("jobs:jobs-detail", args=[self.id])

    def __str__(self):
        return self.title
    
    def clean(self):
        """Validate job data"""
        from django.core.exceptions import ValidationError
        
        if self.last_date and self.last_date < timezone.now():
            raise ValidationError({'last_date': 'Last date cannot be in the past'})
        
        if self.salary_max and self.salary and self.salary_max < self.salary:
            raise ValidationError({'salary_max': 'Maximum salary must be greater than minimum salary'})
        
        if self.vacancy < 1:
            raise ValidationError({'vacancy': 'Vacancy must be at least 1'})


class ApplicationStatus(models.TextChoices):
    PENDING = 'pending', 'Pending Review'
    ACCEPTED = 'accepted', 'Accepted'
    REJECTED = 'rejected', 'Rejected'
    SHORTLISTED = 'shortlisted', 'Shortlisted'
    INTERVIEWED = 'interviewed', 'Interviewed'


class Applicant(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applicants")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    comment = models.TextField(blank=True, null=True)
    status = models.CharField(
        max_length=20, 
        choices=ApplicationStatus.choices,
        default=ApplicationStatus.PENDING,
        db_index=True
    )
    status_updated_at = models.DateTimeField(auto_now_add=True)
    status_updated_by = models.ForeignKey(
        User, 
        null=True, 
        blank=True,
        on_delete=models.SET_NULL, 
        related_name='status_updates'
    )

    class Meta:
        ordering = ["id"]
        unique_together = ["user", "job"]

    def __str__(self):
        return self.user.get_full_name()

    @property
    def get_status(self):
        """Return human-readable status"""
        return self.get_status_display()


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="favorites")
    created_at = models.DateTimeField(default=timezone.now)
    soft_deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.job.title
