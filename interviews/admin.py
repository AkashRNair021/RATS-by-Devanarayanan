from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('application', 'scheduled_for', 'mode', 'outcome')
    list_filter = ('mode', 'outcome')
