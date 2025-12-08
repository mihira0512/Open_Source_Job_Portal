from django.contrib import admin
from django.contrib.flatpages.admin import FlatPageAdmin
from django.contrib.flatpages.models import FlatPage
from django.utils import timezone

# Register your models here.
from jobsapp.models import Job, Applicant, Favorite, ApplicationStatus


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "salary",
        "location",
        "type",
        "category",
        "company_name",
        "last_date",
        "created_at",
        "filled",
        "remote_work",
        "user",
    ]
    list_filter = ["salary", "last_date", "created_at", "user", "filled", "remote_work", "type", "category"]
    search_fields = ["title", "description", "company_name", "location"]
    date_hierarchy = "created_at"
    readonly_fields = ["created_at", "updated_at"]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'category', 'type')
        }),
        ('Company Details', {
            'fields': ('company_name', 'company_description', 'website')
        }),
        ('Job Details', {
            'fields': ('location', 'remote_work', 'experience_required', 'skills_required', 'benefits')
        }),
        ('Compensation', {
            'fields': ('salary', 'salary_max', 'salary_currency')
        }),
        ('Application Settings', {
            'fields': ('last_date', 'vacancy', 'filled', 'tags')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Applicant)
class ApplicantAdmin(admin.ModelAdmin):
    list_display = ["user", "job", "status", "created_at", "updated_at"]
    list_filter = ["status", "created_at", "updated_at"]
    search_fields = ["user__email", "user__first_name", "user__last_name", "job__title"]
    date_hierarchy = "created_at"
    readonly_fields = ["created_at", "updated_at", "status_updated_at"]
    
    actions = [
        "mark_as_pending",
        "mark_as_shortlisted",
        "mark_as_interviewed",
        "mark_as_accepted",
        "mark_as_rejected",
    ]
    
    def mark_as_pending(self, request, queryset):
        """Bulk action to mark applications as pending"""
        updated = queryset.update(
            status=ApplicationStatus.PENDING,
            status_updated_at=timezone.now(),
            status_updated_by=request.user
        )
        self.message_user(request, f"{updated} application(s) marked as Pending.")
    mark_as_pending.short_description = "Mark selected as Pending"
    
    def mark_as_shortlisted(self, request, queryset):
        """Bulk action to mark applications as shortlisted"""
        updated = queryset.update(
            status=ApplicationStatus.SHORTLISTED,
            status_updated_at=timezone.now(),
            status_updated_by=request.user
        )
        self.message_user(request, f"{updated} application(s) marked as Shortlisted.")
    mark_as_shortlisted.short_description = "Mark selected as Shortlisted"
    
    def mark_as_interviewed(self, request, queryset):
        """Bulk action to mark applications as interviewed"""
        updated = queryset.update(
            status=ApplicationStatus.INTERVIEWED,
            status_updated_at=timezone.now(),
            status_updated_by=request.user
        )
        self.message_user(request, f"{updated} application(s) marked as Interviewed.")
    mark_as_interviewed.short_description = "Mark selected as Interviewed"
    
    def mark_as_accepted(self, request, queryset):
        """Bulk action to mark applications as accepted"""
        updated = queryset.update(
            status=ApplicationStatus.ACCEPTED,
            status_updated_at=timezone.now(),
            status_updated_by=request.user
        )
        self.message_user(request, f"{updated} application(s) marked as Accepted.", level='success')
    mark_as_accepted.short_description = "Mark selected as Accepted"
    
    def mark_as_rejected(self, request, queryset):
        """Bulk action to mark applications as rejected"""
        updated = queryset.update(
            status=ApplicationStatus.REJECTED,
            status_updated_at=timezone.now(),
            status_updated_by=request.user
        )
        self.message_user(request, f"{updated} application(s) marked as Rejected.", level='warning')
    mark_as_rejected.short_description = "Mark selected as Rejected"


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ["user", "job", "created_at", "soft_deleted"]
    list_filter = ["soft_deleted", "created_at"]
    search_fields = ["user__email", "job__title"]
    date_hierarchy = "created_at"
