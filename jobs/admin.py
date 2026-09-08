from django.contrib import admin
from .models import JobPosting


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'location', 'status', 'vacancies', 'created_at')
    list_filter = ('status', 'employment_type', 'department')
    search_fields = ('title', 'department', 'location')
