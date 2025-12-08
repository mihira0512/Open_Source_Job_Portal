"""
Dashboard URLs
"""

from django.urls import path
from .views import JobSeekerDashboardAPI, EmployerDashboardAPI, AdminDashboardAPI

app_name = 'dashboard'

urlpatterns = [
    path('jobseeker/', JobSeekerDashboardAPI.as_view(), name='jobseeker-dashboard'),
    path('employer/', EmployerDashboardAPI.as_view(), name='employer-dashboard'),
    path('admin/', AdminDashboardAPI.as_view(), name='admin-dashboard'),
]
