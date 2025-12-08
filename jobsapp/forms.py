from datetime import datetime, timedelta

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from jobsapp.models import Applicant, Job


class CreateJobForm(forms.ModelForm):
    class Meta:
        model = Job
        exclude = ("user", "created_at")
        labels = {
            "last_date": "Last Date",
            "company_name": "Company Name",
            "company_description": "Company Description",
        }

    def is_valid(self):
        valid = super(CreateJobForm, self).is_valid()

        # if already valid, then return True
        if valid:
            return valid
        return valid

    def clean_last_date(self):
        """Validate last_date with improved logic"""
        date = self.cleaned_data["last_date"]
        
        # Use timezone-aware datetime
        now = timezone.now()
        
        # Date must be at least tomorrow
        if date.date() <= now.date():
            raise ValidationError("Last date must be at least tomorrow.")
        
        # Date cannot be more than 90 days in the future
        max_date = now + timedelta(days=90)
        if date > max_date:
            raise ValidationError("Last date cannot be more than 90 days in the future.")
        
        return date
    
    def clean_salary(self):
        """Validate salary field"""
        salary = self.cleaned_data.get("salary", 0)
        
        if salary < 0:
            raise ValidationError("Salary cannot be negative.")
        
        return salary

    def clean_tags(self):
        tags = self.cleaned_data["tags"]
        if len(tags) > 6:
            raise forms.ValidationError("You can't add more than 6 tags")
        return tags

    def save(self, commit=True):
        job = super(CreateJobForm, self).save(commit=False)
        if commit:
            job.save()
            for tag in self.cleaned_data["tags"]:
                job.tags.add(tag)
        return job


class ApplyJobForm(forms.ModelForm):
    class Meta:
        model = Applicant
        fields = ("job",)
